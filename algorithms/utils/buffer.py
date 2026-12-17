import copy
from abc import ABC, abstractmethod
from collections import deque
from typing import Any, Dict, Iterable, List, Optional, Sequence, Union

import numpy as np
import torch

from .utils import get_shape_from_space


class Buffer(ABC):
    """Abstract replay-buffer interface."""

    def __init__(self):
        super().__init__()

    @abstractmethod
    def insert(self, **kwargs):
        """Insert one primitive environment step."""
        raise NotImplementedError

    @abstractmethod
    def clear(self):
        """Clear stored rollout and replay data."""
        raise NotImplementedError


class ReplayBuffer(Buffer):
    """
    Episode replay buffer for PPO rollout data and Q episode replay.

    Alignment
    ---------
    State-aligned arrays have length episode_length + 1:

        obs
        masks
        bad_masks
        value_preds
        returns
        rnn_states_actor
        rnn_states_critic
        global_state
        crucial_states_judgement

    Transition/decision-aligned arrays have length episode_length:

        actions
        rewards
        raw_rewards
        costs
        action_log_probs
        query_mask
        audit_mask

    For an extracted episode with T primitive transitions:

        state-aligned episode fields have length T + 1;
        transition-aligned episode fields have length T.

    Q replay stores only raw trajectory information. The trainer derives:

        dones
        previous_actions
        has_previous_action
        hold_counts
        remaining_times
        deterministic ensemble bootstrap masks
    """

    # Process-global counter. This keeps IDs unique when multiple buffers
    # coexist in the same Python process.
    _global_next_q_episode_id = 0

    @staticmethod
    def _flatten(T: int, N: int, x: np.ndarray) -> np.ndarray:
        """
        Flatten leading [T, N] dimensions.

        Args:
            T:
                Sequence length.

            N:
                Number of sampled chunks.

            x:
                Array with shape [T, N, ...].

        Returns:
            np.ndarray:
                Shape [T * N, ...].
        """
        return x.reshape(T * N, *x.shape[2:])

    def __init__(
        self,
        args,
        num_agents,
        obs_space,
        act_space,
        global_state_space,
    ):
        super().__init__()

        # =============================================================
        # General buffer configuration
        # =============================================================
        self.buffer_size = int(args.buffer_size)
        self.episode_length = int(args.episode_length)
        self.mini_batch_size = int(args.mini_batch_size)
        self.n_rollout_threads = int(args.n_rollout_threads)
        self.num_agents = int(num_agents)

        self.train_start = False
        self.episode_counter = 0

        # =============================================================
        # PPO return/GAE configuration
        # =============================================================
        self.gamma = args.gamma
        self.use_proper_time_limits = args.use_proper_time_limits
        self.use_gae = args.use_gae
        self.gae_lambda = args.gae_lambda

        self.use_reward_reshaping = args.use_reward_reshaping
        self.reward_reshaping_type = args.reward_reshaping_type
        self.use_hit_reward_reshape = args.use_hit_reward_reshape
        self.hit_reward_reshape_ratio = args.hit_reward_reshape_ratio
        self.only_sample_terminal_episodes = (
            args.only_sample_terminal_episodes
        )

        if self.use_reward_reshaping:
            if self.reward_reshaping_type == 1:
                from algorithms.utils.normalization import Normalization

                self.reward_reshape = Normalization(shape=1)
            elif self.reward_reshaping_type == 2:
                from algorithms.utils.normalization import RewardScaling

                self.reward_reshape = RewardScaling(
                    shape=1,
                    gamma=self.gamma,
                )
            else:
                raise ValueError(
                    "Unknown reward_reshaping_type: "
                    f"{self.reward_reshaping_type}."
                )

        # =============================================================
        # Sampling configuration
        # =============================================================
        self.buffer_sample_type = args.buffer_sample_type
        self.use_prior_sample = args.use_prior_sample

        # =============================================================
        # RNN configuration
        # =============================================================
        self.recurrent_hidden_size = int(args.recurrent_hidden_size)
        self.recurrent_hidden_layers = int(args.recurrent_hidden_layers)

        obs_shape = get_shape_from_space(obs_space)
        global_state_shape = get_shape_from_space(global_state_space)
        act_shape = get_shape_from_space(act_space)

        # =============================================================
        # Circular-rollout state
        # =============================================================
        self.last_terminal_index = np.zeros(
            self.n_rollout_threads,
            dtype=np.int64,
        )
        self.last_step_terminal = None
        self.last_terminal_result: List[int] = []
        self.temp_buffer: List[Dict[str, Any]] = []
        self.step = 0

        # =============================================================
        # Episode replay containers
        # =============================================================
        self.replay_buffer = deque(maxlen=self.buffer_size)

        self.q_replay_capacity = int(
            getattr(args, "q_replay_capacity", self.buffer_size)
        )
        if self.q_replay_capacity <= 0:
            raise ValueError("q_replay_capacity must be positive.")

        self.q_replay_buffer = deque(maxlen=self.q_replay_capacity)

        # Episodes finalized since the most recent PPO update. This provides
        # an on-policy episode view without changing the existing sampler.
        self.current_rollout_episodes: List[Dict[str, Any]] = []

        self.win_buffer = deque(maxlen=max(1, round(self.buffer_size / 2)))
        self.defeat_buffer = deque(
            maxlen=max(1, round(self.buffer_size / 2))
        )

        self.result_record = deque(maxlen=self.buffer_size)
        self.episode_reward_record = deque(maxlen=self.buffer_size)

        # Optionally resume ID allocation from configuration.
        configured_id_start = int(
            getattr(args, "q_episode_id_start", 0)
        )
        ReplayBuffer._global_next_q_episode_id = max(
            ReplayBuffer._global_next_q_episode_id,
            configured_id_start,
        )

        # =============================================================
        # Primitive rollout arrays
        # =============================================================

        # State-aligned: o_0, ..., o_T.
        self.obs = np.zeros(
            (
                self.episode_length + 1,
                self.n_rollout_threads,
                self.num_agents,
                *obs_shape,
            ),
            dtype=np.float32,
        )

        self.crucial_states_judgement = np.ones(
            (
                self.episode_length + 1,
                self.n_rollout_threads,
                self.num_agents,
                1,
            ),
            dtype=np.float32,
        )

        # Transition-aligned: a_0, ..., a_{T-1}.
        self.actions = np.zeros(
            (
                self.episode_length,
                self.n_rollout_threads,
                self.num_agents,
                *act_shape,
            ),
            dtype=np.float32,
        )

        self.rewards = np.zeros(
            (
                self.episode_length,
                self.n_rollout_threads,
                self.num_agents,
                1,
            ),
            dtype=np.float32,
        )

        # Q uses raw sparse task rewards. PPO may use reshaped rewards.
        self.raw_rewards = np.zeros_like(self.rewards)

        self.costs = np.zeros(
            (
                self.episode_length,
                self.n_rollout_threads,
                self.num_agents,
                1,
            ),
            dtype=np.float32,
        )

        # masks[t] = 1 - done[t - 1].
        #
        # Therefore transition t is terminal iff masks[t + 1] == 0.
        self.masks = np.ones(
            (
                self.episode_length + 1,
                self.n_rollout_threads,
                self.num_agents,
                1,
            ),
            dtype=np.float32,
        )

        self.bad_masks = np.ones_like(self.masks)

        self.action_log_probs = np.zeros(
            (
                self.episode_length,
                self.n_rollout_threads,
                self.num_agents,
                1,
            ),
            dtype=np.float32,
        )

        self.value_preds = np.zeros(
            (
                self.episode_length + 1,
                self.n_rollout_threads,
                self.num_agents,
                1,
            ),
            dtype=np.float32,
        )

        self.returns = np.zeros_like(self.value_preds)

        # Actual PPO query decision. Audit queries are included.
        self.query_mask = np.zeros(
            (
                self.episode_length,
                self.n_rollout_threads,
                self.num_agents,
                1,
            ),
            dtype=np.float32,
        )

        # Audit override indicator. This is retained for diagnostics only.
        self.audit_mask = np.zeros_like(self.query_mask)

        self.rnn_states_actor = np.zeros(
            (
                self.episode_length + 1,
                self.n_rollout_threads,
                self.num_agents,
                self.recurrent_hidden_layers,
                self.recurrent_hidden_size,
            ),
            dtype=np.float32,
        )

        self.rnn_states_critic = np.zeros_like(
            self.rnn_states_actor
        )

        self.global_state = np.zeros(
            (
                self.episode_length + 1,
                self.n_rollout_threads,
                1,
                *global_state_shape,
            ),
            dtype=np.float32,
        )

        # =============================================================
        # Evaluation rollout arrays
        # =============================================================
        self.eval_obs = np.zeros(
            (
                self.episode_length + 1,
                self.n_rollout_threads,
                self.num_agents,
                *obs_shape,
            ),
            dtype=np.float32,
        )

        self.eval_rewards = np.zeros(
            (
                self.episode_length,
                self.n_rollout_threads,
                self.num_agents,
                1,
            ),
            dtype=np.float32,
        )

        self.eval_actions = np.zeros(
            (
                self.episode_length,
                self.n_rollout_threads,
                self.num_agents,
                *act_shape,
            ),
            dtype=np.float32,
        )

        self.eval_masks = np.ones(
            (
                self.episode_length + 1,
                self.n_rollout_threads,
                self.num_agents,
                1,
            ),
            dtype=np.float32,
        )

        self.eval_query_mask = np.zeros(
            (
                self.episode_length,
                self.n_rollout_threads,
                self.num_agents,
                1,
            ),
            dtype=np.float32,
        )

        self.eval_buffer = deque(maxlen=self.buffer_size)
        self.eval_result_record = deque(maxlen=18)
        self.eval_success_rate_record = deque(maxlen=self.buffer_size)
        self.eval_rew_record = deque(maxlen=self.buffer_size)

        self.eval_win_buffer = deque(
            maxlen=max(1, round(self.buffer_size / 2))
        )
        self.eval_defeat_buffer = deque(
            maxlen=max(1, round(self.buffer_size / 2))
        )

        self.eval_last_terminal_index = np.zeros(
            self.n_rollout_threads,
            dtype=np.int64,
        )
        self.eval_last_step_terminal = None
        self.eval_step = 0

    # =================================================================
    # Episode identity and replay access
    # =================================================================

    @classmethod
    def allocate_global_q_episode_id(cls) -> int:
        """
        Allocate a process-global monotonically increasing episode ID.

        Returns:
            int:
                Unique episode ID.

        Notes:
            FIFO eviction does not reuse IDs. For multi-process collectors,
            the runner must provide a process-shared allocator or assign IDs
            centrally before inserting episodes into Q replay.
        """
        episode_id = int(cls._global_next_q_episode_id)
        cls._global_next_q_episode_id += 1
        return episode_id

    def append_completed_episode(
        self,
        episode: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Append one finalized episode to PPO and Q replay.

        Args:
            episode:
                Complete, immutable episode dictionary. PPO returns and
                advantages must already be present.

        Returns:
            dict:
                The same episode object.

        Notes:
            Deques store the same dictionary reference. Large trajectory
            arrays are not duplicated.
        """
        required_fields = (
            "obs",
            "actions",
            "raw_rewards",
            "masks",
            "rnn_states_actor",
            "query_mask",
            "returns",
            "advantages",
        )

        missing_fields = [
            name
            for name in required_fields
            if name not in episode
        ]
        if missing_fields:
            raise KeyError(
                "Finalized episode is missing fields: "
                f"{missing_fields}."
            )

        if "q_episode_id" not in episode:
            episode["q_episode_id"] = (
                self.allocate_global_q_episode_id()
            )

        self.replay_buffer.append(episode)
        self.q_replay_buffer.append(episode)
        self.current_rollout_episodes.append(episode)

        result = int(episode.get("result", -1))
        if result == 1:
            self.win_buffer.append(episode)
        elif result == 0:
            self.defeat_buffer.append(episode)

        self.episode_counter += 1
        return episode

    def get_q_replay_episodes(self) -> List[Dict[str, Any]]:
        """
        Return Q replay episode references.

        Returns:
            list[dict]:
                CPU-resident episode references. Arrays are not copied.
        """
        return list(self.q_replay_buffer)

    def get_current_rollout_episodes(self) -> List[Dict[str, Any]]:
        """
        Return episodes completed in the current PPO collection window.

        Returns:
            list[dict]:
                CPU-resident episode references.
        """
        return list(self.current_rollout_episodes)

    def clear_current_rollout_episodes(self) -> None:
        """Clear only the current on-policy episode view."""
        self.current_rollout_episodes.clear()

    def after_ppo_update(self) -> None:
        """
        Mark the current on-policy episode collection as consumed.

        Historical replay and Q replay remain intact.
        """
        self.clear_current_rollout_episodes()

    def get_replay_state(self) -> Dict[str, Any]:
        """
        Return replay metadata needed for checkpointing.

        Returns:
            dict:
                Global next Q episode ID and local counters.
        """
        return {
            "global_next_q_episode_id": int(
                ReplayBuffer._global_next_q_episode_id
            ),
            "episode_counter": int(self.episode_counter),
            "q_replay_capacity": int(self.q_replay_capacity),
        }

    def load_replay_state(self, state: Optional[Dict[str, Any]]) -> None:
        """
        Restore replay metadata.

        Args:
            state:
                State returned by get_replay_state().
        """
        if not state:
            return

        if "global_next_q_episode_id" in state:
            ReplayBuffer._global_next_q_episode_id = max(
                ReplayBuffer._global_next_q_episode_id,
                int(state["global_next_q_episode_id"]),
            )

        if "episode_counter" in state:
            self.episode_counter = int(state["episode_counter"])

    # =================================================================
    # Derived PPO data
    # =================================================================

    @property
    def advantages(self) -> np.ndarray:
        """
        Return globally normalized primitive-step advantages.

        Notes:
            The current PPO trainer re-normalizes the selected query-state
            advantages. This property is retained for compatibility.
        """
        advantages = self.returns[:-1] - self.value_preds[:-1]
        return (
            advantages - advantages.mean()
        ) / (advantages.std() + 1e-5)

    def cal_average_critical_state_interval_step(self) -> float:
        """
        Legacy diagnostic retained for compatibility.

        Returns:
            float:
                Average interval between recorded critical/query states.
        """
        total_query_count = 0.0
        total_transition_count = 0.0

        for episode in self.replay_buffer:
            field = episode.get(
                "query_mask",
                episode.get("crucial_states_judgement"),
            )
            if field is None:
                continue

            query_mask = np.asarray(field)
            total_query_count += float(np.sum(query_mask > 0.5))
            total_transition_count += float(
                np.asarray(episode["actions"]).shape[0]
            )

        if total_query_count <= 0.0:
            return max(total_transition_count, 1.0)

        return total_transition_count / total_query_count

    # =================================================================
    # Circular trajectory helpers
    # =================================================================

    @staticmethod
    def _slice_transition_field(
        array: np.ndarray,
        start_step: int,
        end_step: int,
        capacity: int,
    ) -> np.ndarray:
        """
        Extract transition-aligned data from a circular buffer.

        Args:
            array:
                Shape [capacity, ...].

            start_step:
                First transition index.

            end_step:
                Exclusive transition end index in [0, capacity].

            capacity:
                Transition capacity.

        Returns:
            np.ndarray:
                Shape [T, ...].
        """
        if end_step > start_step:
            return array[start_step:end_step]

        return np.concatenate(
            (
                array[start_step:capacity],
                array[0:end_step],
            ),
            axis=0,
        )

    @staticmethod
    def _slice_state_field(
        array: np.ndarray,
        start_step: int,
        end_step: int,
        capacity: int,
    ) -> np.ndarray:
        """
        Extract state-aligned data for a circular transition interval.

        Args:
            array:
                Shape [capacity + 1, ...].

            start_step:
                Initial state index.

            end_step:
                Number/index of the state after the final transition.

            capacity:
                Transition capacity.

        Returns:
            np.ndarray:
                Shape [T + 1, ...].
        """
        if end_step > start_step:
            return array[start_step : end_step + 1]

        # After a ring wrap, state zero is a copy of the state at the previous
        # physical endpoint. Therefore the first segment excludes array[L],
        # and the second segment includes state end_step.
        return np.concatenate(
            (
                array[start_step:capacity],
                array[0 : end_step + 1],
            ),
            axis=0,
        )

    @staticmethod
    def data_process(
        episode_start,
        episode_end,
        episode_length,
        ori_data,
    ):
        """
        Legacy circular transition slicing helper.

        Output behavior is preserved for existing callers.
        """
        if episode_start < episode_end:
            return ori_data[episode_start:episode_end, :, :]

        return np.concatenate(
            (
                ori_data[episode_start:episode_length, :, :],
                ori_data[0:episode_end, :, :],
            ),
            axis=0,
        )

    # =================================================================
    # Active trajectory inspection
    # =================================================================

    def get_sampling_1v1states_sequences(self) -> list:
        """
        Return state sequences for currently unfinished environments.

        Returns:
            tuple:
                obs:
                    Array with the same allocation shape as self.obs.

                episode_length:
                    int64 array [n_rollout_threads].
        """
        buf_step = self.step + 1
        episode_lengths = np.zeros(
            self.n_rollout_threads,
            dtype=np.int64,
        )
        obs = np.zeros_like(self.obs)

        for env_index in range(self.n_rollout_threads):
            start = int(self.last_terminal_index[env_index])

            if start < buf_step:
                length = buf_step - start
                episode_lengths[env_index] = length
                obs[:length, env_index] = self.obs[
                    start:buf_step,
                    env_index,
                ]
            else:
                first = self.obs[
                    start:self.episode_length,
                    env_index,
                ]
                second = self.obs[
                    0:buf_step,
                    env_index,
                ]
                sequence = np.concatenate((first, second), axis=0)
                episode_lengths[env_index] = sequence.shape[0]
                obs[: sequence.shape[0], env_index] = sequence

        return obs, episode_lengths

    def get_eval_sampling_1v1states_sequences(self) -> list:
        """Evaluation counterpart of get_sampling_1v1states_sequences()."""
        buf_step = self.eval_step + 1
        episode_lengths = np.zeros(
            self.n_rollout_threads,
            dtype=np.int64,
        )
        obs = np.zeros_like(self.eval_obs)

        for env_index in range(self.n_rollout_threads):
            start = int(self.eval_last_terminal_index[env_index])

            if start < buf_step:
                length = buf_step - start
                episode_lengths[env_index] = length
                obs[:length, env_index] = self.eval_obs[
                    start:buf_step,
                    env_index,
                ]
            else:
                first = self.eval_obs[
                    start:self.episode_length,
                    env_index,
                ]
                second = self.eval_obs[
                    0:buf_step,
                    env_index,
                ]
                sequence = np.concatenate((first, second), axis=0)
                episode_lengths[env_index] = sequence.shape[0]
                obs[: sequence.shape[0], env_index] = sequence

        return obs, episode_lengths

    # =================================================================
    # Primitive insertion
    # =================================================================

    def insert(
        self,
        obs: np.ndarray,
        actions: np.ndarray,
        rewards: np.ndarray,
        masks: np.ndarray,
        action_log_probs: np.ndarray,
        value_preds: np.ndarray,
        rnn_states_actor: np.ndarray,
        rnn_states_critic: np.ndarray,
        global_state: np.ndarray = None,
        hit_infos: list = None,
        terminal_sign: list = None,
        crucial_states_judgement=None,
        bad_masks: Union[np.ndarray, None] = None,
        costs: np.ndarray = None,
        **kwargs,
    ):
        """
        Insert one primitive transition.

        Args:
            obs:
                Next observation o_{t+1}.

            actions:
                Actual executed action a_t.

            rewards:
                Primitive reward r_t.

            masks:
                masks[t+1] = 1 - done_t.

            action_log_probs:
                PPO action log-probability at query states. Hold states may
                contain zero placeholders.

            value_preds:
                Value prediction V(o_t).

            rnn_states_actor:
                Actor recurrent state aligned with o_{t+1}.

            rnn_states_critic:
                Critic recurrent state aligned with o_{t+1}.

            query_mask in kwargs:
                Actual PPO query indicator. Includes audit queries.

            audit_mask in kwargs:
                Training-time audit override indicator.
        """
        current_step = self.step

        self.obs[current_step + 1] = np.asarray(obs).copy()
        self.actions[current_step] = np.asarray(actions).copy()

        raw_rewards = np.asarray(rewards).copy()
        self.raw_rewards[current_step] = raw_rewards

        processed_rewards = raw_rewards.copy()
        if self.use_reward_reshaping:
            processed_rewards = self.reward_reshape(processed_rewards)

        self.rewards[current_step] = processed_rewards
        self.masks[current_step + 1] = np.asarray(masks).copy()

        self.action_log_probs[current_step] = np.asarray(
            action_log_probs
        ).copy()
        self.value_preds[current_step] = np.asarray(value_preds).copy()

        self.rnn_states_actor[current_step + 1] = np.asarray(
            rnn_states_actor
        ).copy()
        self.rnn_states_critic[current_step + 1] = np.asarray(
            rnn_states_critic
        ).copy()

        if global_state is not None:
            self.global_state[current_step + 1] = np.asarray(
                global_state
            ).copy()

        if bad_masks is not None:
            self.bad_masks[current_step + 1] = np.asarray(
                bad_masks
            ).copy()

        if costs is not None:
            self.costs[current_step] = np.asarray(costs).copy()

        query_mask = kwargs.get("query_mask")
        audit_mask = kwargs.get("audit_mask")

        # Legacy compatibility: old callers may still pass the same indicator
        # through crucial_states_judgement.
        if query_mask is None:
            query_mask = crucial_states_judgement

        if query_mask is None:
            raise ValueError(
                "query_mask is required for query-restricted PPO."
            )

        query_mask = np.asarray(query_mask, dtype=np.float32)
        self.query_mask[current_step] = query_mask.copy()

        if crucial_states_judgement is not None:
            self.crucial_states_judgement[current_step] = np.asarray(
                crucial_states_judgement,
                dtype=np.float32,
            ).copy()
        else:
            # Compatibility only. Proposed PPO/Q reads query_mask directly.
            self.crucial_states_judgement[current_step] = (
                query_mask.copy()
            )

        if audit_mask is None:
            audit_mask = np.zeros_like(query_mask, dtype=np.float32)
        else:
            audit_mask = np.asarray(audit_mask, dtype=np.float32)

        invalid_audit = (
            (audit_mask > 0.5)
            & (query_mask <= 0.5)
        )
        if np.any(invalid_audit):
            raise ValueError(
                "audit_mask=1 requires actual query_mask=1."
            )

        self.audit_mask[current_step] = audit_mask.copy()

        # Optional hit-reward redistribution affects PPO reshaped rewards only.
        if (
            hit_infos is not None
            and self.use_hit_reward_reshape
            and len(hit_infos) > 0
        ):
            for hit_info in hit_infos:
                env_index = int(hit_info[3])
                shooter_agent_index = int(round(hit_info[0])) - 1
                launch_step = int(hit_info[2])

                launch_index = (
                    int(self.last_terminal_index[env_index])
                    + launch_step
                ) % self.episode_length

                bonus = (
                    self.hit_reward_reshape_ratio
                    * processed_rewards[env_index][
                        shooter_agent_index
                    ][0]
                )

                self.rewards[launch_index][env_index][
                    shooter_agent_index
                ][0] += bonus

                processed_rewards[env_index][shooter_agent_index][0] *= (
                    1.0 - self.hit_reward_reshape_ratio
                )

            self.rewards[current_step] = processed_rewards

        # Episodes that terminated during the previous insertion can now be
        # finalized because the next-step value is available.
        if self.last_step_terminal:
            self.replay_buffer_refrash(
                self.last_step_terminal
            )

        terminal_sign = terminal_sign or []

        if terminal_sign:
            for signed_env_order in terminal_sign:
                result = 1 if int(signed_env_order) > 0 else 0
                self.result_record.append(result)
                self.last_terminal_result.append(result)

            for signed_env_order in terminal_sign:
                self.episode_save(signed_env_order)

                env_index = abs(int(signed_env_order)) - 1
                self.last_terminal_index[env_index] = current_step + 1

            self.last_step_terminal = (
                np.abs(np.asarray(terminal_sign, dtype=np.int64)) - 1
            ).tolist()
        else:
            self.last_step_terminal = []

        self.step = (current_step + 1) % self.episode_length

        if self.step == 0:
            self.turn_2_head()

    # =================================================================
    # Episode extraction/finalization
    # =================================================================

    def _extra_episode_fields(
        self,
        env_index: int,
        start_step: int,
        end_step: int,
    ) -> Dict[str, Any]:
        """
        Hook for SharedReplayBuffer-specific fields.

        Returns:
            dict:
                Extra episode fields.
        """
        return {}

    def episode_save(self, env_order):
        """
        Extract one completed episode from circular rollout storage.

        Args:
            env_order:
                Signed 1-based environment identifier. Sign represents result.

        Returns:
            None.
        """
        signed_env_order = int(env_order)
        result = 1 if signed_env_order > 0 else 0
        env_index = abs(signed_env_order) - 1

        if not 0 <= env_index < self.n_rollout_threads:
            raise IndexError(
                f"Invalid signed env order: {env_order}."
            )

        start_step = int(self.last_terminal_index[env_index])
        end_step = int(self.step + 1)

        # State-aligned fields: T + 1.
        obs = self._slice_state_field(
            self.obs[:, env_index],
            start_step,
            end_step,
            self.episode_length,
        ).copy()

        masks = self._slice_state_field(
            self.masks[:, env_index],
            start_step,
            end_step,
            self.episode_length,
        ).copy()

        bad_masks = self._slice_state_field(
            self.bad_masks[:, env_index],
            start_step,
            end_step,
            self.episode_length,
        ).copy()

        value_preds = self._slice_state_field(
            self.value_preds[:, env_index],
            start_step,
            end_step,
            self.episode_length,
        ).copy()

        rnn_states_actor = self._slice_state_field(
            self.rnn_states_actor[:, env_index],
            start_step,
            end_step,
            self.episode_length,
        ).copy()

        rnn_states_critic = self._slice_state_field(
            self.rnn_states_critic[:, env_index],
            start_step,
            end_step,
            self.episode_length,
        ).copy()

        global_state = self._slice_state_field(
            self.global_state[:, env_index],
            start_step,
            end_step,
            self.episode_length,
        ).copy()

        crucial_states_judgement = self._slice_state_field(
            self.crucial_states_judgement[:, env_index],
            start_step,
            end_step,
            self.episode_length,
        ).copy()

        # Transition/decision-aligned fields: T.
        actions = self._slice_transition_field(
            self.actions[:, env_index],
            start_step,
            end_step,
            self.episode_length,
        ).copy()

        rewards = self._slice_transition_field(
            self.rewards[:, env_index],
            start_step,
            end_step,
            self.episode_length,
        ).copy()

        raw_rewards = self._slice_transition_field(
            self.raw_rewards[:, env_index],
            start_step,
            end_step,
            self.episode_length,
        ).copy()

        action_log_probs = self._slice_transition_field(
            self.action_log_probs[:, env_index],
            start_step,
            end_step,
            self.episode_length,
        ).copy()

        query_mask = self._slice_transition_field(
            self.query_mask[:, env_index],
            start_step,
            end_step,
            self.episode_length,
        ).copy()

        audit_mask = self._slice_transition_field(
            self.audit_mask[:, env_index],
            start_step,
            end_step,
            self.episode_length,
        ).copy()

        costs = self._slice_transition_field(
            self.costs[:, env_index],
            start_step,
            end_step,
            self.episode_length,
        ).copy()

        transition_count = actions.shape[0]

        if transition_count <= 0:
            raise ValueError("Cannot save an empty episode.")

        state_count = obs.shape[0]

        if state_count != transition_count + 1:
            raise RuntimeError(
                "Episode alignment error: "
                f"obs={state_count}, actions={transition_count}."
            )

        for name, field in (
            ("rewards", rewards),
            ("raw_rewards", raw_rewards),
            ("action_log_probs", action_log_probs),
            ("query_mask", query_mask),
            ("audit_mask", audit_mask),
            ("costs", costs),
        ):
            if field.shape[0] != transition_count:
                raise RuntimeError(
                    f"{name} length {field.shape[0]} does not match "
                    f"actions length {transition_count}."
                )

        for name, field in (
            ("masks", masks),
            ("bad_masks", bad_masks),
            ("value_preds", value_preds),
            ("rnn_states_actor", rnn_states_actor),
            ("rnn_states_critic", rnn_states_critic),
        ):
            if field.shape[0] != state_count:
                raise RuntimeError(
                    f"{name} length {field.shape[0]} does not match "
                    f"state count {state_count}."
                )

        if np.max(query_mask[0]) <= 0.5:
            raise ValueError(
                "The first primitive decision of an episode must query PPO."
            )

        invalid_audit = (
            (audit_mask > 0.5)
            & (query_mask <= 0.5)
        )
        if np.any(invalid_audit):
            raise ValueError(
                "Stored audit mask is inconsistent with actual query mask."
            )

        terminal_utility = float(np.sum(raw_rewards))

        episode = {
            "obs": obs,
            "actions": actions,
            "rewards": rewards,
            "raw_rewards": raw_rewards,
            "query_mask": query_mask,
            "audit_mask": audit_mask,
            "masks": masks,
            "bad_masks": bad_masks,
            "action_log_probs": action_log_probs,
            "value_preds": value_preds,
            "rnn_states_actor": rnn_states_actor,
            "rnn_states_critic": rnn_states_critic,
            "global_state": global_state,
            "crucial_states_judgement": crucial_states_judgement,
            "costs": costs,
            "result": int(result),
            "win": int(result),
            "terminal_utility": terminal_utility,
        }

        episode.update(
            self._extra_episode_fields(
                env_index,
                start_step,
                end_step,
            )
        )

        self.episode_reward_record.append(
            float(np.sum(rewards))
        )
        self.temp_buffer.append(episode)

    def replay_buffer_refrash(self, last_step_terminal):
        """
        Compute PPO returns/advantages and finalize pending episodes.

        Args:
            last_step_terminal:
                Environment indices corresponding to pending temp episodes.

        Returns:
            None.
        """
        if last_step_terminal is None:
            return

        env_indices = list(last_step_terminal)
        if not env_indices:
            return

        if len(self.temp_buffer) < len(env_indices):
            raise RuntimeError(
                "temp_buffer has fewer episodes than pending terminals."
            )

        if len(self.last_terminal_result) < len(env_indices):
            raise RuntimeError(
                "last_terminal_result has fewer entries than pending "
                "terminals."
            )

        for env_index in env_indices:
            episode = self.temp_buffer.pop(0)

            rewards = episode["rewards"]
            value_preds = episode["value_preds"]
            masks = episode["masks"]
            bad_masks = episode["bad_masks"]

            # Preserve the existing one-step-delayed bootstrap behavior.
            next_value = self.value_preds[self.step][env_index].copy()

            returns = np.zeros_like(value_preds)

            returns = self.compute_returns(
                next_value=next_value,
                value_preds=value_preds.copy(),
                rewards=rewards,
                masks=masks,
                bad_masks=bad_masks,
                returns=returns,
            )

            advantages = returns[:-1] - value_preds[:-1]
            advantages = (
                advantages - advantages.mean()
            ) / (advantages.std() + 1e-5)

            episode["returns"] = returns
            episode["advantages"] = advantages

            # Assign the ID exactly once, in actual Q replay insertion order.
            episode["q_episode_id"] = (
                self.allocate_global_q_episode_id()
            )

            expected_result = int(self.last_terminal_result.pop(0))
            if int(episode.get("result", expected_result)) != expected_result:
                raise RuntimeError(
                    "Episode result order is inconsistent with terminal "
                    "result order."
                )

            self.append_completed_episode(episode)

    # =================================================================
    # Ring wrap/reset
    # =================================================================

    def turn_2_head(self):
        """
        Copy state-aligned endpoint data to state index zero.

        Transition-aligned arrays are overwritten by the next insertion and
        are therefore not copied.
        """
        self.obs[0] = self.obs[-1].copy()
        self.masks[0] = self.masks[-1].copy()
        self.bad_masks[0] = self.bad_masks[-1].copy()
        self.value_preds[0] = self.value_preds[-1].copy()
        self.returns[0] = self.returns[-1].copy()
        self.rnn_states_actor[0] = self.rnn_states_actor[-1].copy()
        self.rnn_states_critic[0] = self.rnn_states_critic[-1].copy()
        self.global_state[0] = self.global_state[-1].copy()
        self.crucial_states_judgement[0] = (
            self.crucial_states_judgement[-1].copy()
        )

    def clear(self, reset_episode_id: bool = False):
        """
        Clear rollout arrays and replay containers.

        Args:
            reset_episode_id:
                Reset the process-global Q episode counter. This should only
                be true when starting a new independent experiment.
        """
        self.step = 0
        self.last_step_terminal = None
        self.last_terminal_result = []
        self.temp_buffer = []

        self.last_terminal_index = np.zeros_like(
            self.last_terminal_index,
            dtype=np.int64,
        )

        self.obs.fill(0.0)
        self.crucial_states_judgement.fill(0.0)
        self.actions.fill(0.0)
        self.rewards.fill(0.0)
        self.raw_rewards.fill(0.0)
        self.costs.fill(0.0)

        self.masks.fill(1.0)
        self.bad_masks.fill(1.0)

        self.action_log_probs.fill(0.0)
        self.value_preds.fill(0.0)
        self.returns.fill(0.0)
        self.query_mask.fill(0.0)
        self.audit_mask.fill(0.0)
        self.rnn_states_actor.fill(0.0)
        self.rnn_states_critic.fill(0.0)
        self.global_state.fill(0.0)

        self.replay_buffer.clear()
        self.q_replay_buffer.clear()
        self.current_rollout_episodes.clear()
        self.win_buffer.clear()
        self.defeat_buffer.clear()
        self.result_record.clear()
        self.episode_reward_record.clear()

        self.episode_counter = 0
        self.train_start = False

        if reset_episode_id:
            ReplayBuffer._global_next_q_episode_id = 0

    # =================================================================
    # Evaluation
    # =================================================================

    def eval_insert(
        self,
        obs: np.ndarray,
        actions: np.ndarray,
        rewards: np.ndarray,
        masks: np.ndarray,
        terminal_sign: list = None,
        **kwargs,
    ):
        """
        Insert one evaluation primitive transition.

        The existing call interface is unchanged. query_mask may be passed
        through kwargs to support evaluation metrics.
        """
        current_step = self.eval_step

        self.eval_obs[current_step + 1] = np.asarray(obs).copy()
        self.eval_actions[current_step] = np.asarray(actions).copy()

        processed_rewards = np.asarray(rewards).copy()
        if self.use_reward_reshaping:
            processed_rewards = self.reward_reshape(processed_rewards)

        self.eval_rewards[current_step] = processed_rewards
        self.eval_masks[current_step + 1] = np.asarray(masks).copy()

        query_mask = kwargs.get("query_mask")
        if query_mask is None:
            # Full-query fallback preserves old evaluation callers.
            query_mask = np.ones_like(
                self.eval_query_mask[current_step]
            )

        self.eval_query_mask[current_step] = np.asarray(
            query_mask,
            dtype=np.float32,
        ).copy()

        terminal_sign = terminal_sign or []

        for signed_env_order in terminal_sign:
            result = 1 if int(signed_env_order) > 0 else 0
            self.eval_result_record.append(result)

            env_index = abs(int(signed_env_order)) - 1
            start_step = int(
                self.eval_last_terminal_index[env_index]
            )
            end_step = current_step + 1

            episode_obs = self._slice_state_field(
                self.eval_obs[:, env_index],
                start_step,
                end_step,
                self.episode_length,
            ).copy()

            episode_masks = self._slice_state_field(
                self.eval_masks[:, env_index],
                start_step,
                end_step,
                self.episode_length,
            ).copy()

            episode_actions = self._slice_transition_field(
                self.eval_actions[:, env_index],
                start_step,
                end_step,
                self.episode_length,
            ).copy()

            episode_rewards = self._slice_transition_field(
                self.eval_rewards[:, env_index],
                start_step,
                end_step,
                self.episode_length,
            ).copy()

            episode_query_mask = self._slice_transition_field(
                self.eval_query_mask[:, env_index],
                start_step,
                end_step,
                self.episode_length,
            ).copy()

            episode = {
                "obs": episode_obs,
                "actions": episode_actions,
                "rewards": episode_rewards,
                "masks": episode_masks,
                "query_mask": episode_query_mask,
                "result": int(result),
                "win": int(result),
                "terminal_utility": float(
                    np.sum(episode_rewards)
                ),
            }

            self.eval_buffer.append(episode)

            if result == 1:
                self.eval_win_buffer.append(episode)
            else:
                self.eval_defeat_buffer.append(episode)

            self.eval_last_terminal_index[env_index] = end_step

        self.eval_step = (current_step + 1) % self.episode_length

        if self.eval_step == 0:
            self.eval_obs[0] = self.eval_obs[-1].copy()
            self.eval_masks[0] = self.eval_masks[-1].copy()

    def eval_reset(self):
        """Reset evaluation rollout arrays without changing training replay."""
        self.eval_obs.fill(0.0)
        self.eval_rewards.fill(0.0)
        self.eval_actions.fill(0.0)
        self.eval_masks.fill(1.0)
        self.eval_query_mask.fill(0.0)

        self.eval_last_terminal_index = np.zeros(
            self.n_rollout_threads,
            dtype=np.int64,
        )
        self.eval_last_step_terminal = None
        self.eval_step = 0

    # =================================================================
    # PPO returns
    # =================================================================

    def compute_returns(
        self,
        next_value,
        value_preds,
        rewards,
        masks,
        bad_masks,
        returns,
    ):
        """
        Compute full primitive-trajectory returns or GAE targets.

        Args:
            next_value:
                Value prediction after the episode segment.

            value_preds:
                State values, shape [T + 1, ...].

            rewards:
                Primitive rewards, shape [T, ...].

            masks:
                State masks, shape [T + 1, ...].

            bad_masks:
                Time-limit masks, shape [T + 1, ...].

            returns:
                Output array, shape [T + 1, ...].

        Returns:
            np.ndarray:
                Computed returns.
        """
        if self.use_proper_time_limits:
            if self.use_gae:
                value_preds[-1] = next_value
                gae = 0

                for step in reversed(range(rewards.shape[0])):
                    td_delta = (
                        rewards[step]
                        + self.gamma
                        * value_preds[step + 1]
                        * masks[step + 1]
                        - value_preds[step]
                    )

                    gae = (
                        td_delta
                        + self.gamma
                        * self.gae_lambda
                        * masks[step + 1]
                        * gae
                    )

                    gae = gae * bad_masks[step + 1]
                    returns[step] = gae + value_preds[step]
            else:
                returns[-1] = next_value

                for step in reversed(range(rewards.shape[0])):
                    returns[step] = (
                        (
                            returns[step + 1]
                            * self.gamma
                            * masks[step + 1]
                            + rewards[step]
                        )
                        * bad_masks[step + 1]
                        + (1 - bad_masks[step + 1])
                        * value_preds[step]
                    )
        else:
            if self.use_gae:
                value_preds[-1] = next_value
                gae = 0

                for step in reversed(range(rewards.shape[0])):
                    td_delta = (
                        rewards[step]
                        + self.gamma
                        * value_preds[step + 1]
                        * masks[step + 1]
                        - value_preds[step]
                    )

                    gae = (
                        td_delta
                        + self.gamma
                        * self.gae_lambda
                        * masks[step + 1]
                        * gae
                    )

                    returns[step] = gae + value_preds[step]
            else:
                returns[-1] = next_value

                for step in reversed(range(rewards.shape[0])):
                    returns[step] = (
                        returns[step + 1]
                        * self.gamma
                        * masks[step + 1]
                        + rewards[step]
                    )

        return returns

    # =================================================================
    # Sampling helpers
    # =================================================================

    @staticmethod
    def _episode_source(
        buffers: Sequence["ReplayBuffer"],
        current_rollout_only: bool,
    ) -> List[Dict[str, Any]]:
        """
        Collect episodes for PPO sampling.

        Args:
            buffers:
                ReplayBuffer sequence.

            current_rollout_only:
                Use only episodes completed since the previous PPO update.

        Returns:
            list[dict].
        """
        episodes = []

        for buffer in buffers:
            if current_rollout_only:
                episodes.extend(buffer.current_rollout_episodes)
            elif buffer.use_prior_sample:
                episodes.extend(buffer.win_buffer)
                episodes.extend(buffer.defeat_buffer)
            else:
                episodes.extend(buffer.replay_buffer)

        return episodes

    @staticmethod
    def _episode_batch_sampler(
        episodes: Sequence[Dict[str, Any]],
        mini_batch_num: int,
        mini_batch_size: int,
    ):
        """Yield dictionary episode minibatches."""
        total_episode_count = len(episodes)

        if total_episode_count == 0:
            return

        batch_size = min(
            max(1, int(mini_batch_size)),
            total_episode_count,
        )

        batch_count = min(
            max(1, total_episode_count // batch_size),
            max(1, int(mini_batch_num)),
        )

        permutation = torch.randperm(total_episode_count).numpy()

        for batch_index in range(batch_count):
            indices = permutation[
                batch_index * batch_size :
                (batch_index + 1) * batch_size
            ]
            yield [episodes[int(index)] for index in indices]

    @staticmethod
    def _legacy_flat_sampler(
        buffers: Sequence["ReplayBuffer"],
        episodes: Sequence[Dict[str, Any]],
        mini_batch_num: int,
        data_chunk_length: int,
        shared: bool,
    ):
        """
        Preserve the legacy flatten/agent sampler output tuple.

        This path is retained for algorithms that still consume tuple batches.
        Proposed query-restricted PPO should normally use episode_batch mode.
        """
        if not episodes:
            return

        field_names = [
            "obs",
            "masks",
            "bad_masks",
            "value_preds",
            "rnn_states_actor",
            "rnn_states_critic",
            "global_state",
            "crucial_states_judgement",
            "returns",
            "advantages",
            "actions",
            "rewards",
            "action_log_probs",
            "costs",
        ]

        if shared:
            field_names.extend(("share_obs", "active_masks"))

        collected = {name: [] for name in field_names}

        for episode in episodes:
            transition_count = np.asarray(
                episode["actions"]
            ).shape[0]

            state_fields = {
                "obs",
                "masks",
                "bad_masks",
                "value_preds",
                "rnn_states_actor",
                "rnn_states_critic",
                "global_state",
                "crucial_states_judgement",
                "returns",
                "share_obs",
                "active_masks",
            }

            for name in field_names:
                if name not in episode:
                    raise KeyError(
                        f"Legacy sampler requires episode field '{name}'."
                    )

                value = np.asarray(episode[name])

                if name in state_fields:
                    value = value[:transition_count]
                else:
                    value = value[:transition_count]

                collected[name].append(value)

        for name in field_names:
            collected[name] = np.concatenate(
                collected[name],
                axis=0,
            )

        sample_type = buffers[0].buffer_sample_type
        num_agents = buffers[0].num_agents

        if sample_type == "flatten_batch":
            for name in field_names:
                value = collected[name]

                if name == "global_state" and value.shape[1] == 1:
                    value = np.tile(value, (1, num_agents, 1))

                collected[name] = value.reshape(
                    -1,
                    *value.shape[2:],
                )

        total_samples = collected["obs"].shape[0]
        chunk_length = max(1, int(data_chunk_length))
        chunk_count = total_samples // chunk_length

        if chunk_count <= 0:
            return

        mini_batch_size = min(
            buffers[0].mini_batch_size,
            chunk_count,
        )

        mini_batch_count = min(
            max(1, chunk_count // mini_batch_size),
            max(1, int(mini_batch_num)),
        )

        permutation = torch.randperm(chunk_count).numpy()

        for batch_index in range(mini_batch_count):
            chunk_indices = permutation[
                batch_index * mini_batch_size :
                (batch_index + 1) * mini_batch_size
            ]

            batches = {name: [] for name in field_names}

            for chunk_index in chunk_indices:
                start = int(chunk_index) * chunk_length
                end = start + chunk_length

                for name in field_names:
                    batches[name].append(
                        collected[name][start:end]
                    )

            L = chunk_length
            N = len(chunk_indices)

            for name in field_names:
                if name in ("rnn_states_actor", "rnn_states_critic"):
                    # Preserve the initial recurrent state of each chunk.
                    initial_states = [
                        chunk[0]
                        for chunk in batches[name]
                    ]
                    batches[name] = np.stack(initial_states, axis=0)
                else:
                    stacked = np.stack(batches[name], axis=1)
                    batches[name] = ReplayBuffer._flatten(
                        L,
                        N,
                        stacked,
                    )

            if shared:
                yield (
                    batches["obs"],
                    batches["share_obs"],
                    batches["actions"],
                    batches["masks"],
                    batches["active_masks"],
                    batches["action_log_probs"],
                    batches["advantages"],
                    batches["returns"],
                    batches["value_preds"],
                    batches["rnn_states_actor"],
                    batches["rnn_states_critic"],
                    batches["rewards"],
                    batches["costs"],
                    batches["global_state"],
                    batches["crucial_states_judgement"],
                )
            else:
                next_obs_parts = []

                for episode in episodes:
                    next_obs_parts.append(
                        np.asarray(episode["obs"])[1:]
                    )

                total_next_obs = np.concatenate(
                    next_obs_parts,
                    axis=0,
                )

                if sample_type == "flatten_batch":
                    total_next_obs = total_next_obs.reshape(
                        -1,
                        *total_next_obs.shape[2:],
                    )

                next_obs_batch = []
                for chunk_index in chunk_indices:
                    start = int(chunk_index) * chunk_length
                    end = start + chunk_length
                    next_obs_batch.append(total_next_obs[start:end])

                next_obs_batch = ReplayBuffer._flatten(
                    L,
                    N,
                    np.stack(next_obs_batch, axis=1),
                )

                yield (
                    batches["obs"],
                    next_obs_batch,
                    batches["actions"],
                    batches["masks"],
                    batches["action_log_probs"],
                    batches["advantages"],
                    batches["returns"],
                    batches["value_preds"],
                    batches["rnn_states_actor"],
                    batches["rnn_states_critic"],
                    batches["rewards"],
                    batches["costs"],
                    batches["global_state"],
                    batches["crucial_states_judgement"],
                )

    @staticmethod
    def sampler(
        buffer: Union[Buffer, List[Buffer]],
        mini_batch_num: int,
        data_chunk_length: int,
    ):
        """
        Existing sampler interface.

        Its function signature and output structures are unchanged.
        Historical replay behavior is also retained for compatibility.
        """
        buffers = (
            [buffer]
            if isinstance(buffer, ReplayBuffer)
            else list(buffer)
        )

        if not buffers:
            return

        episodes = ReplayBuffer._episode_source(
            buffers,
            current_rollout_only=False,
        )

        sample_type = buffers[0].buffer_sample_type

        if sample_type == "episode_batch":
            yield from ReplayBuffer._episode_batch_sampler(
                episodes,
                mini_batch_num,
                buffers[0].mini_batch_size,
            )
            return

        if sample_type in ("flatten_batch", "agent_batch"):
            yield from ReplayBuffer._legacy_flat_sampler(
                buffers,
                episodes,
                mini_batch_num,
                data_chunk_length,
                shared=False,
            )
            return

        raise ValueError(
            f"Unknown buffer_sample_type: {sample_type}."
        )

    @staticmethod
    def on_policy_sampler(
        buffer: Union[Buffer, List[Buffer]],
        mini_batch_num: int,
        data_chunk_length: int,
    ):
        """
        New sampler using only current on-policy episodes.

        The output structure matches ReplayBuffer.sampler(). This method is
        added without changing the existing sampler interface.
        """
        buffers = (
            [buffer]
            if isinstance(buffer, ReplayBuffer)
            else list(buffer)
        )

        if not buffers:
            return

        episodes = ReplayBuffer._episode_source(
            buffers,
            current_rollout_only=True,
        )

        sample_type = buffers[0].buffer_sample_type

        if sample_type == "episode_batch":
            yield from ReplayBuffer._episode_batch_sampler(
                episodes,
                mini_batch_num,
                buffers[0].mini_batch_size,
            )
            return

        if sample_type in ("flatten_batch", "agent_batch"):
            yield from ReplayBuffer._legacy_flat_sampler(
                buffers,
                episodes,
                mini_batch_num,
                data_chunk_length,
                shared=False,
            )
            return

        raise ValueError(
            f"Unknown buffer_sample_type: {sample_type}."
        )

    @staticmethod
    def get_prior_episodes(
        buffer: Union[Buffer, List[Buffer]],
    ):
        """Return the legacy prior-episode groups."""
        buffers = (
            [buffer]
            if isinstance(buffer, ReplayBuffer)
            else list(buffer)
        )

        total_episode_groups = []

        for replay in buffers:
            total_episode_groups.append(
                list(replay.win_buffer)
                + list(replay.eval_win_buffer)
            )
            total_episode_groups.append(
                list(replay.defeat_buffer)
            )

        return total_episode_groups


class SharedReplayBuffer(ReplayBuffer):
    """
    ReplayBuffer extension with centralized/shared observations.

    The public insertion and sampler interfaces remain compatible with the
    original SharedReplayBuffer.
    """

    def __init__(
        self,
        args,
        num_agents,
        obs_space,
        share_obs_space,
        act_space,
        global_state_space,
    ):
        super().__init__(
            args,
            num_agents,
            obs_space,
            act_space,
            global_state_space,
        )

        share_obs_shape = get_shape_from_space(share_obs_space)

        self.share_obs = np.zeros(
            (
                self.episode_length + 1,
                self.n_rollout_threads,
                self.num_agents,
                *share_obs_shape,
            ),
            dtype=np.float32,
        )

        self.active_masks = np.ones_like(self.masks)

    def insert(
        self,
        obs: np.ndarray,
        share_obs: np.ndarray,
        actions: np.ndarray,
        rewards: np.ndarray,
        masks: np.ndarray,
        action_log_probs: np.ndarray,
        value_preds: np.ndarray,
        rnn_states_actor: np.ndarray,
        rnn_states_critic: np.ndarray,
        global_state: np.ndarray = None,
        bad_masks: Union[np.ndarray, None] = None,
        hit_info: list = None,
        terminal_sign: list = None,
        active_masks: Union[np.ndarray, None] = None,
        available_actions: Union[np.ndarray, None] = None,
        crucial_states_judgement=None,
        query_mask: np.ndarray = None,
        audit_mask: np.ndarray = None,
        **kwargs,
    ):
        """
        Insert one shared-buffer primitive transition.

        The original positional argument order is preserved. query_mask and
        audit_mask are optional keyword additions.
        """
        current_step = self.step

        self.share_obs[current_step + 1] = np.asarray(
            share_obs
        ).copy()

        if active_masks is not None:
            self.active_masks[current_step + 1] = np.asarray(
                active_masks
            ).copy()

        hit_infos = None
        if hit_info is not None:
            if (
                isinstance(hit_info, list)
                and hit_info
                and isinstance(hit_info[0], (list, tuple, np.ndarray))
            ):
                hit_infos = hit_info
            else:
                hit_infos = [hit_info]

        super().insert(
            obs=obs,
            actions=actions,
            rewards=rewards,
            masks=masks,
            action_log_probs=action_log_probs,
            value_preds=value_preds,
            rnn_states_actor=rnn_states_actor,
            rnn_states_critic=rnn_states_critic,
            global_state=global_state,
            hit_infos=hit_infos,
            terminal_sign=terminal_sign,
            crucial_states_judgement=crucial_states_judgement,
            bad_masks=bad_masks,
            costs=kwargs.get("costs"),
            query_mask=query_mask,
            audit_mask=audit_mask,
        )

    def _extra_episode_fields(
        self,
        env_index: int,
        start_step: int,
        end_step: int,
    ) -> Dict[str, Any]:
        """Extract SharedReplayBuffer-specific state fields."""
        share_obs = self._slice_state_field(
            self.share_obs[:, env_index],
            start_step,
            end_step,
            self.episode_length,
        ).copy()

        active_masks = self._slice_state_field(
            self.active_masks[:, env_index],
            start_step,
            end_step,
            self.episode_length,
        ).copy()

        return {
            "share_obs": share_obs,
            "active_masks": active_masks,
        }

    def turn_2_head(self):
        """Copy shared state-aligned endpoint data after ring wrap."""
        super().turn_2_head()
        self.share_obs[0] = self.share_obs[-1].copy()
        self.active_masks[0] = self.active_masks[-1].copy()

    def clear(self, reset_episode_id: bool = False):
        """Clear base and shared rollout data."""
        super().clear(reset_episode_id=reset_episode_id)
        self.share_obs.fill(0.0)
        self.active_masks.fill(1.0)

    @staticmethod
    def sampler(
        buffer: Union[Buffer, List[Buffer]],
        mini_batch_num: int,
        data_chunk_length: int,
    ):
        """
        Existing SharedReplayBuffer sampler interface.

        The output structures are unchanged.
        """
        buffers = (
            [buffer]
            if isinstance(buffer, SharedReplayBuffer)
            else list(buffer)
        )

        if not buffers:
            return

        episodes = ReplayBuffer._episode_source(
            buffers,
            current_rollout_only=False,
        )

        sample_type = buffers[0].buffer_sample_type

        if sample_type == "episode_batch":
            yield from ReplayBuffer._episode_batch_sampler(
                episodes,
                mini_batch_num,
                buffers[0].mini_batch_size,
            )
            return

        if sample_type in ("flatten_batch", "agent_batch"):
            yield from ReplayBuffer._legacy_flat_sampler(
                buffers,
                episodes,
                mini_batch_num,
                data_chunk_length,
                shared=True,
            )
            return

        raise ValueError(
            f"Unknown buffer_sample_type: {sample_type}."
        )

    @staticmethod
    def on_policy_sampler(
        buffer: Union[Buffer, List[Buffer]],
        mini_batch_num: int,
        data_chunk_length: int,
    ):
        """
        Shared-buffer on-policy sampler.

        Output structures match SharedReplayBuffer.sampler().
        """
        buffers = (
            [buffer]
            if isinstance(buffer, SharedReplayBuffer)
            else list(buffer)
        )

        if not buffers:
            return

        episodes = ReplayBuffer._episode_source(
            buffers,
            current_rollout_only=True,
        )

        sample_type = buffers[0].buffer_sample_type

        if sample_type == "episode_batch":
            yield from ReplayBuffer._episode_batch_sampler(
                episodes,
                mini_batch_num,
                buffers[0].mini_batch_size,
            )
            return

        if sample_type in ("flatten_batch", "agent_batch"):
            yield from ReplayBuffer._legacy_flat_sampler(
                buffers,
                episodes,
                mini_batch_num,
                data_chunk_length,
                shared=True,
            )
            return

        raise ValueError(
            f"Unknown buffer_sample_type: {sample_type}."
        )