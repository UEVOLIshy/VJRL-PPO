from typing import Any, Dict, List, Optional, Sequence, Union

import numpy as np
import torch
import torch.nn as nn

from .ppo_policy import PPOPolicy
from ..utils.buffer import ReplayBuffer
from ..utils.utils import check, get_gard_norm


class PPOTrainer:
    """
    PPO trainer with an auxiliary recurrent discrete-action Q ensemble.

    Training organization
    ---------------------
    PPO:
        - Uses the latest on-policy rollout.
        - Updates actor, critic, and entropy only at actual PPO query states.
        - Is updated independently from Q.

    Q ensemble:
        - Uses a dedicated FIFO episode replay.
        - Uses all primitive transitions, including query, hold, and audit
          query transitions.
        - Uses the current PPO actor under torch.no_grad() to evaluate the
          query branch of the TD target.
        - Uses a Polyak target Q ensemble for TD bootstrap.
        - Is updated at a lower configurable frequency than PPO.
        - Uses global q_episode_id for replay-age filtering.
        - Uses deterministic episode-ID-based bootstrap assignment.
    """

    def __init__(
        self,
        args,
        device: torch.device = torch.device("cpu"),
    ):
        """
        Args:
            args:
                Training configuration namespace.

            device:
                Device used for PPO and Q optimization.

        Returns:
            None.
        """
        self.args = args
        self.device = device
        self.tpdv = {
            "dtype": torch.float32,
            "device": device,
        }

        # =============================================================
        # PPO configuration
        # =============================================================
        self.gamma = args.gamma
        self.train_counter = 0

        self.ppo_epoch = args.ppo_epoch
        self.clip_param = args.clip_param
        self.use_clipped_value_loss = args.use_clipped_value_loss
        self.num_mini_batch = args.num_mini_batch
        self.mini_batch_size = args.mini_batch_size
        self.value_loss_coef = args.value_loss_coef
        self.entropy_coef = args.entropy_coef

        self.maximum_reward_value = args.maximum_reward_value

        if args.hyperparameter_search:
            self.max_train_steps = int(args.search_terminating_steps)
        else:
            self.max_train_steps = int(args.num_env_steps)

        self.use_max_grad_norm = args.use_max_grad_norm
        self.max_grad_norm = args.max_grad_norm

        self.use_recurrent_policy = args.use_recurrent_policy

        if self.use_recurrent_policy:
            self.data_chunk_length = args.data_chunk_length
        else:
            self.data_chunk_length = 1

        # Keep this field for compatibility with the existing framework.
        self.entropy_coef_ratio = 1.0

        # =============================================================
        # Q configuration
        # =============================================================
        self.use_q_critic = getattr(args, "use_q_critic", True)

        # Q must optimize the same objective as PPO. Unless q_gamma is set
        # explicitly, inherit the PPO discount factor so that the gate and
        # the PPO critic share one notion of value.
        q_gamma_arg = getattr(args, "q_gamma", None)
        self.q_gamma = float(
            getattr(args, "gamma", 1.0)
            if q_gamma_arg is None
            else q_gamma_arg
        )

        # Q is updated once every q_update_interval PPO optimization cycles.
        self.q_update_interval = max(
            1,
            int(getattr(args, "q_update_interval", 1)),
        )

        # Number of episode batches optimized whenever Q is activated.
        self.q_updates_per_train = max(
            1,
            int(getattr(args, "q_updates_per_train", 4)),
        )

        # Number of episodes sampled per Q optimizer step.
        self.q_episode_batch_size = max(
            1,
            int(
                getattr(
                    args,
                    "q_episode_batch_size",
                    self.mini_batch_size,
                )
            ),
        )

        # Recurrent Q chunk configuration.
        self.q_chunk_length = max(
            1,
            int(getattr(args, "q_chunk_length", 128)),
        )
        self.q_burn_in = max(
            0,
            int(getattr(args, "q_burn_in", 32)),
        )

        # A chunk is a truncated view of a complete episode. The sparse
        # terminal reward normally lies beyond the chunk end, so it would
        # never enter the TD target and Q collapses to a constant.
        #
        # use_chunk_tail_return:
        #   True  -> the bootstrap of the last transition of the chunk is
        #            completed with the discounted return-to-go of the stored
        #            episode tail (default).
        #   False -> pure TD everywhere (the pre-patch behaviour).
        #
        # q_tail_mix_alpha (only the last transition of each chunk):
        #   alpha = 1.0  -> full MC tail,  y = r + gamma * G_{t+1}
        #   alpha = 0.0  -> pure TD,       y = r + gamma * Qbar(x_{t+1}, a_t)
        #   0 < alpha < 1 -> blend,
        #                   y = r + gamma * [(1 - alpha) * Qbar + alpha * G]
        #   Ignored when use_chunk_tail_return is False.
        self.use_chunk_tail_return = bool(
            getattr(args, "use_chunk_tail_return", True)
        )
        self.q_tail_mix_alpha = min(
            max(float(getattr(args, "q_tail_mix_alpha", 1.0)), 0.0),
            1.0,
        )

        self.q_max_grad_norm = float(
            getattr(
                args,
                "q_max_grad_norm",
                self.max_grad_norm,
            )
        )

        # Q reward normalization.
        #
        # The task reward is already sparse and small (episode utility is on
        # the order of 1e-3 .. 1), so Q must not shrink it further. Dividing
        # by maximum_reward_value (80) used to drive every Q value towards
        # zero and made the gate score numerically meaningless.
        reward_scale = getattr(args, "q_reward_scale", 1.0)
        self.q_reward_scale = max(
            float(abs(reward_scale)),
            1e-6,
        )

        # Maximum age measured in global episode-ID distance.
        #
        # q_max_episode_age < 0:
        #     disable explicit filtering and use all episodes currently in
        #     the FIFO replay.
        self.q_max_episode_age = int(
            getattr(args, "q_max_episode_age", 100)
        )

        # Probability that an episode is assigned to each Q member.
        self.q_bootstrap_prob = float(
            np.clip(
                getattr(args, "q_bootstrap_prob", 0.8),
                0.0,
                1.0,
            )
        )

        # Stable seed used by deterministic episode-ID bootstrap mapping.
        self.q_bootstrap_seed = int(
            getattr(args, "q_bootstrap_seed", 2027)
        )

        self.q_update_counter = 0

    # =================================================================
    # General episode helpers
    # =================================================================

    @staticmethod
    def _get_episode_field(
        episode: Dict[str, Any],
        names: Sequence[str],
        required: bool = True,
    ) -> Any:
        """
        Read the first available field from an episode dictionary.

        Args:
            episode:
                Episode dictionary.

            names:
                Candidate field names.

            required:
                Whether to raise an error when none of the names exists.

        Returns:
            Episode field or None.
        """
        for name in names:
            if name in episode:
                return episode[name]

        if required:
            raise KeyError(
                f"Episode is missing one of required fields: {list(names)}."
            )

        return None

    @staticmethod
    def _time_array(
        value: Any,
        name: str,
    ) -> np.ndarray:
        """
        Convert an episode field into a time-major NumPy array.

        Args:
            value:
                Array-like value whose first axis represents time.

            name:
                Field name used in validation messages.

        Returns:
            np.ndarray:
                Shape [T, ...].

        Notes:
            Singleton environment dimensions such as [T, 1, ...] are
            removed while trailing feature/RNN dimensions are preserved.
        """
        array = np.asarray(value)

        while array.ndim >= 3 and array.shape[1] == 1:
            array = np.squeeze(array, axis=1)

        if array.ndim == 0:
            raise ValueError(
                f"{name} must contain a time axis."
            )

        return array

    @classmethod
    def _time_scalar(
        cls,
        value: Any,
        name: str,
    ) -> np.ndarray:
        """
        Convert a scalar-per-time-step field to shape [T].

        Args:
            value:
                Array-like with shape [T], [T, 1], or equivalent singleton
                environment dimensions.

            name:
                Field name used in validation messages.

        Returns:
            np.ndarray:
                Shape [T].
        """
        array = cls._time_array(value, name)

        if array.ndim == 1:
            return array

        if array.ndim == 2 and array.shape[-1] == 1:
            return array[:, 0]

        raise ValueError(
            f"{name} must have one scalar per time step, "
            f"but received shape {array.shape}."
        )

    def _collect_q_episode_pool(self, buffer):
        """
        Collect episodes from the dedicated Q FIFO replay.

        Args:
            buffer:
                ReplayBuffer or list[ReplayBuffer].

        Returns:
            list[dict]:
                CPU-resident Q replay episode references.
        """
        buffers = (
            [buffer]
            if isinstance(buffer, ReplayBuffer)
            else list(buffer)
        )

        episodes = []

        for replay in buffers:
            if hasattr(replay, "get_q_replay_episodes"):
                episodes.extend(
                    replay.get_q_replay_episodes()
                )
            elif hasattr(replay, "q_replay_buffer"):
                episodes.extend(
                    list(replay.q_replay_buffer)
                )
            else:
                raise AttributeError(
                    "The supplied buffer does not expose a dedicated "
                    "Q replay buffer."
                )

        return episodes

    def _normalize_q_reward(
        self,
        reward: np.ndarray,
    ) -> np.ndarray:
        """
        Normalize Q TD rewards.

        Args:
            reward:
                np.ndarray with shape [T].

        Returns:
            np.ndarray:
                Float32 array with shape [T].
        """
        return (
            np.asarray(reward, dtype=np.float32)
            / self.q_reward_scale
        )

    # =================================================================
    # Deterministic episode-level bootstrap
    # =================================================================

    @staticmethod
    def _mix_uint64(value: int) -> int:
        """
        Produce a stable unsigned 64-bit integer mix.

        Args:
            value:
                Integer key.

        Returns:
            int:
                Stable unsigned 64-bit mixed value.

        Notes:
            This avoids Python's built-in hash(), whose result may change
            across processes or runs.
        """
        mask = (1 << 64) - 1
        value = int(value) & mask

        value = (
            value + 0x9E3779B97F4A7C15
        ) & mask

        value = (
            (value ^ (value >> 30))
            * 0xBF58476D1CE4E5B9
        ) & mask

        value = (
            (value ^ (value >> 27))
            * 0x94D049BB133111EB
        ) & mask

        value = value ^ (value >> 31)

        return value & mask

    def _bootstrap_mask_from_episode_id(
        self,
        episode_id: int,
        num_heads: int,
    ) -> np.ndarray:
        """
        Deterministically assign an episode to Q ensemble members.

        Args:
            episode_id:
                Globally unique, monotonically increasing Q episode ID.

            num_heads:
                Number of Q ensemble members K_Q.

        Returns:
            np.ndarray:
                Boolean mask with shape [K_Q].

                mask[k] == True means Q member k trains on this episode.

        Notes:
            At least one member is always activated. The same episode ID
            always maps to the same mask after checkpoint restoration.
        """
        episode_id = int(episode_id)
        num_heads = int(num_heads)

        if episode_id < 0:
            raise ValueError(
                f"q_episode_id must be non-negative, got {episode_id}."
            )

        if num_heads <= 0:
            raise ValueError(
                f"num_heads must be positive, got {num_heads}."
            )

        mask = np.zeros(num_heads, dtype=np.bool_)

        for head_id in range(num_heads):
            key = (
                episode_id
                ^ self.q_bootstrap_seed
                ^ (
                    (head_id + 1)
                    * 0x9E3779B97F4A7C15
                )
            )

            mixed = self._mix_uint64(key)

            # Stable pseudo-uniform value in [0, 1).
            uniform_value = (
                mixed & ((1 << 53) - 1)
            ) / float(1 << 53)

            mask[head_id] = (
                uniform_value < self.q_bootstrap_prob
            )

        # Ensure that every episode trains at least one Q member.
        if not mask.any():
            fallback = self._mix_uint64(
                episode_id ^ self.q_bootstrap_seed
            )
            mask[fallback % num_heads] = True

        return mask

    # =================================================================
    # Replay freshness filtering
    # =================================================================

    def _filter_recent_q_episodes(
        self,
        episodes: Sequence[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """
        Filter Q replay episodes using global episode-ID age.

        Args:
            episodes:
                CPU-resident episode dictionaries. Every episode must
                contain q_episode_id.

        Returns:
            list[dict]:
                Recent episodes ordered by increasing q_episode_id.

        Age definition:
            age_i = latest_q_episode_id - q_episode_id_i

        Notes:
            q_max_episode_age < 0 disables explicit filtering and uses all
            episodes currently retained by the FIFO replay.
        """
        if not episodes:
            return []

        indexed_episodes = []

        for episode in episodes:
            if "q_episode_id" not in episode:
                raise KeyError(
                    "Every Q replay episode must contain q_episode_id."
                )

            episode_id = int(episode["q_episode_id"])

            if episode_id < 0:
                raise ValueError(
                    f"q_episode_id must be non-negative, got {episode_id}."
                )

            indexed_episodes.append(
                (episode_id, episode)
            )

        indexed_episodes.sort(
            key=lambda item: item[0]
        )

        episode_ids = [
            episode_id
            for episode_id, _ in indexed_episodes
        ]

        if len(set(episode_ids)) != len(episode_ids):
            raise ValueError(
                "Q replay contains duplicate q_episode_id values."
            )

        if self.q_max_episode_age < 0:
            return [
                episode
                for _, episode in indexed_episodes
            ]

        latest_episode_id = episode_ids[-1]
        minimum_episode_id = (
            latest_episode_id
            - self.q_max_episode_age
        )

        return [
            episode
            for episode_id, episode in indexed_episodes
            if episode_id >= minimum_episode_id
        ]

    # =================================================================
    # PPO minibatch update
    # =================================================================

    @staticmethod
    def _empty_ppo_info() -> Dict[str, float]:
        """
        Return zero-valued PPO optimization diagnostics.
        """
        return {
            "value_loss": 0.0,
            "policy_loss": 0.0,
            "policy_entropy_loss": 0.0,
            "actor_grad_norm": 0.0,
            "critic_grad_norm": 0.0,
            "ratio": 0.0,
            "ppo_updates": 0,
        }

    def ppo_update(
        self,
        policy: PPOPolicy,
        sample: Sequence[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        Perform one PPO minibatch update at actual query states only.

        Args:
            policy:
                PPOPolicy.

            sample:
                Sequence of trajectory dictionaries.

                Required fields:
                    obs: [T, obs_dim] or [T + 1, obs_dim]
                    actions: [T, 1]
                    returns: [T, 1]
                    advantages: [T, 1]
                    value_preds: [T, 1] or [T + 1, 1]
                    action_log_probs: [T, 1]
                    rnn_states_actor: [T, ...] or [T + 1, ...]
                    rnn_states_critic: [T, ...] or [T + 1, ...]
                    masks: [T, 1] or [T + 1, 1]
                    query_mask: [T] or [T + 1]

        Returns:
            dict:
                Scalar PPO losses, ratio, gradient norms, and updated flag.
        """
        if not sample:
            raise ValueError(
                "PPO minibatch sample cannot be empty."
            )

        if not isinstance(sample[0], dict):
            raise TypeError(
                "PPO sample must contain trajectory dictionaries."
            )

        batch = {
            "obs": [],
            "actions": [],
            "returns": [],
            "advantages": [],
            "value_preds": [],
            "action_log_probs": [],
            "rnn_states_actor": [],
            "rnn_states_critic": [],
            "masks": [],
        }

        for episode in sample:
            actions = self._time_array(
                episode["actions"],
                "actions",
            )
            transition_count = int(actions.shape[0])

            query_mask = self._time_scalar(
                self._get_episode_field(
                    episode,
                    ["query_mask"],
                ),
                "query_mask",
            )

            if query_mask.shape[0] < transition_count:
                raise ValueError(
                    "query_mask must contain at least one entry per action: "
                    f"actions={transition_count}, "
                    f"query_mask={query_mask.shape[0]}."
                )

            fields = {
                "obs": self._time_array(
                    episode["obs"],
                    "obs",
                )[:transition_count],
                "actions": actions[:transition_count],
                "returns": self._time_array(
                    episode["returns"],
                    "returns",
                )[:transition_count],
                "advantages": self._time_array(
                    episode["advantages"],
                    "advantages",
                )[:transition_count],
                "value_preds": self._time_array(
                    episode["value_preds"],
                    "value_preds",
                )[:transition_count],
                "action_log_probs": self._time_array(
                    episode["action_log_probs"],
                    "action_log_probs",
                )[:transition_count],
                "rnn_states_actor": self._time_array(
                    episode["rnn_states_actor"],
                    "rnn_states_actor",
                )[:transition_count],
                "rnn_states_critic": self._time_array(
                    episode["rnn_states_critic"],
                    "rnn_states_critic",
                )[:transition_count],
                "masks": self._time_array(
                    episode["masks"],
                    "masks",
                )[:transition_count],
            }

            query_indices = np.flatnonzero(
                query_mask[:transition_count] > 0.5
            )

            if query_indices.size == 0:
                continue

            for field_name, field_value in fields.items():
                batch[field_name].append(
                    field_value[query_indices]
                )

        if not batch["obs"]:
            zero = torch.zeros(
                (),
                dtype=torch.float32,
                device=self.device,
            )

            return {
                "policy_loss": zero,
                "value_loss": zero,
                "policy_entropy_loss": zero,
                "ratio": torch.ones(
                    (),
                    dtype=torch.float32,
                    device=self.device,
                ),
                "actor_grad_norm": 0.0,
                "critic_grad_norm": 0.0,
                "updated": False,
            }

        obs_batch = check(
            np.concatenate(batch["obs"], axis=0)
        ).to(**self.tpdv)

        actions_batch = check(
            np.concatenate(batch["actions"], axis=0)
        ).to(**self.tpdv)

        returns_batch = check(
            np.concatenate(batch["returns"], axis=0)
        ).to(**self.tpdv)

        value_preds_batch = check(
            np.concatenate(batch["value_preds"], axis=0)
        ).to(**self.tpdv)

        old_log_probs_batch = check(
            np.concatenate(
                batch["action_log_probs"],
                axis=0,
            )
        ).to(**self.tpdv)

        masks_batch = check(
            np.concatenate(batch["masks"], axis=0)
        ).to(**self.tpdv)

        actor_rnn_batch = check(
            np.concatenate(
                batch["rnn_states_actor"],
                axis=0,
            )
        ).to(**self.tpdv)

        critic_rnn_batch = check(
            np.concatenate(
                batch["rnn_states_critic"],
                axis=0,
            )
        ).to(**self.tpdv)

        advantages_batch = check(
            np.concatenate(
                batch["advantages"],
                axis=0,
            )
        ).to(**self.tpdv)

        # Only query-state advantages participate in PPO optimization.
        advantages_batch = (
            advantages_batch
            - advantages_batch.mean()
        ) / (
            advantages_batch.std(unbiased=False)
            + 1e-8
        )

        values, action_log_probs, dist_entropy = (
            policy.evaluate_actions(
                obs_batch,
                actor_rnn_batch,
                critic_rnn_batch,
                actions_batch,
                masks_batch,
            )
        )

        ratio = torch.exp(
            action_log_probs
            - old_log_probs_batch
        )

        surrogate_1 = ratio * advantages_batch

        surrogate_2 = torch.clamp(
            ratio,
            1.0 - self.clip_param,
            1.0 + self.clip_param,
        ) * advantages_batch

        policy_loss = -torch.min(
            surrogate_1,
            surrogate_2,
        ).sum(
            dim=-1,
            keepdim=True,
        ).mean()

        if self.use_clipped_value_loss:
            value_pred_clipped = (
                value_preds_batch
                + (
                    values
                    - value_preds_batch
                ).clamp(
                    -self.clip_param,
                    self.clip_param,
                )
            )

            value_loss = 0.5 * torch.max(
                (values - returns_batch).pow(2),
                (
                    value_pred_clipped
                    - returns_batch
                ).pow(2),
            ).mean()
        else:
            value_loss = 0.5 * (
                values - returns_batch
            ).pow(2).mean()

        if torch.is_tensor(dist_entropy):
            policy_entropy_loss = -dist_entropy.mean()
        else:
            policy_entropy_loss = torch.as_tensor(
                -dist_entropy,
                dtype=torch.float32,
                device=self.device,
            )

        actor_loss = (
            policy_loss
            + self.entropy_coef
            * self.entropy_coef_ratio
            * policy_entropy_loss
        )

        critic_loss = (
            self.value_loss_coef
            * value_loss
        )

        policy.optimizer_actor.zero_grad()
        actor_loss.backward()

        if self.use_max_grad_norm:
            actor_grad_norm = nn.utils.clip_grad_norm_(
                policy.actor.parameters(),
                self.max_grad_norm,
            ).item()
        else:
            actor_grad_norm = get_gard_norm(
                policy.actor.parameters()
            )

        policy.optimizer_actor.step()

        policy.optimizer_critic.zero_grad()
        critic_loss.backward()

        if self.use_max_grad_norm:
            critic_grad_norm = nn.utils.clip_grad_norm_(
                policy.critic.parameters(),
                self.max_grad_norm,
            ).item()
        else:
            critic_grad_norm = get_gard_norm(
                policy.critic.parameters()
            )

        policy.optimizer_critic.step()

        return {
            "policy_loss": policy_loss.detach(),
            "value_loss": value_loss.detach(),
            "policy_entropy_loss": (
                policy_entropy_loss.detach()
            ),
            "ratio": ratio.detach().mean(),
            "actor_grad_norm": actor_grad_norm,
            "critic_grad_norm": critic_grad_norm,
            "updated": True,
        }

    def update_ppo(
        self,
        policy: PPOPolicy,
        rollout_buffer: Union[
            ReplayBuffer,
            List[ReplayBuffer],
        ],
    ) -> Dict[str, float]:
        """
        Execute one complete PPO optimization cycle using only the
        current on‑policy rollout (not historical replay).

        Args:
            policy: PPOPolicy.
            rollout_buffer: Latest on‑policy rollout buffer(s).

        Returns:
            dict: PPO diagnostics averaged over successful minibatch updates.
        """
        info = self._empty_ppo_info()
        update_count = 0

        # Ensure the policy uses the training execution context.
        if hasattr(policy, "use_training_context"):
            policy.use_training_context()

        for _ in range(self.ppo_epoch):
            # Use the on‑policy sampler to avoid re‑training on old episodes.
            data_generator = ReplayBuffer.on_policy_sampler(
                rollout_buffer,
                self.num_mini_batch,
                self.data_chunk_length,
            )

            for sample in data_generator:
                update = self.ppo_update(
                    policy,
                    sample,
                )

                if not update["updated"]:
                    continue

                for key in (
                    "value_loss",
                    "policy_loss",
                    "policy_entropy_loss",
                    "actor_grad_norm",
                    "critic_grad_norm",
                    "ratio",
                ):
                    value = update[key]
                    if torch.is_tensor(value):
                        value = value.item()
                    info[key] += float(value)

                update_count += 1

        if update_count > 0:
            for key in (
                "value_loss",
                "policy_loss",
                "policy_entropy_loss",
                "actor_grad_norm",
                "critic_grad_norm",
                "ratio",
            ):
                info[key] /= update_count

        info["ppo_updates"] = update_count
        return info
    # =================================================================
    # Q replay canonicalization
    # =================================================================

    def _build_q_training_episode(
        self,
        policy: PPOPolicy,
        episode: Dict[str, Any],
    ) -> Optional[Dict[str, Any]]:
        """
        Build an ephemeral canonical Q-training episode.

        Args:
            policy:
                PPOPolicy. Required attributes:
                    episode_limit
                    q_num_heads

            episode:
                Minimal Q replay episode.

                Required:
                    obs:
                        [T + 1, obs_dim]

                    actions:
                        [T] or [T, 1]

                    q_rewards or raw_rewards:
                        [T] or [T, 1]

                    query_mask:
                        [T], [T, 1], or [T + 1, 1]

                    masks:
                        [T + 1] or [T + 1, 1]

                    rnn_states_actor:
                        [T + 1, ...]

                    q_episode_id:
                        Globally unique scalar integer.

        Returns:
            dict or None:
                State-aligned fields have length T + 1.
                Transition-aligned fields have length T.

        Derived fields:
            dones
            previous_actions
            has_previous_action
            hold_counts
            remaining_times
            bootstrap_mask
        """
        actions = self._time_scalar(
            self._get_episode_field(
                episode,
                ["actions"],
            ),
            "actions",
        ).astype(np.int64)

        transition_count = int(actions.shape[0])

        if transition_count <= 0:
            return None

        state_count = transition_count + 1

        obs = self._time_array(
            self._get_episode_field(
                episode,
                ["obs"],
            ),
            "obs",
        ).astype(np.float32)

        masks = self._time_scalar(
            self._get_episode_field(
                episode,
                ["masks"],
            ),
            "masks",
        ).astype(np.float32)

        rnn_states_actor = self._time_array(
            self._get_episode_field(
                episode,
                ["rnn_states_actor"],
            ),
            "rnn_states_actor",
        ).astype(np.float32)

        if obs.shape[0] < state_count:
            raise ValueError(
                "Q training requires obs with T + 1 states: "
                f"T={transition_count}, obs.shape={obs.shape}."
            )

        if masks.shape[0] < state_count:
            raise ValueError(
                "Q training requires masks with T + 1 entries: "
                f"T={transition_count}, masks.shape={masks.shape}."
            )

        if rnn_states_actor.shape[0] < state_count:
            raise ValueError(
                "Q target evaluation requires rnn_states_actor "
                "with T + 1 entries: "
                f"T={transition_count}, "
                f"shape={rnn_states_actor.shape}."
            )

        obs = obs[:state_count]
        masks = masks[:state_count]
        rnn_states_actor = (
            rnn_states_actor[:state_count]
        )

        q_rewards_raw = self._get_episode_field(
            episode,
            ["q_rewards", "raw_rewards"],
        )

        q_rewards = self._time_scalar(
            q_rewards_raw,
            "q_rewards/raw_rewards",
        ).astype(np.float32)

        if q_rewards.shape[0] < transition_count:
            raise ValueError(
                "Q reward sequence is shorter than actions: "
                f"actions={transition_count}, "
                f"q_rewards={q_rewards.shape[0]}."
            )

        q_rewards = self._normalize_q_reward(
            q_rewards[:transition_count]
        )

        query_mask = self._time_scalar(
            self._get_episode_field(
                episode,
                ["query_mask"],
            ),
            "query_mask",
        ).astype(np.float32)

        if query_mask.shape[0] < transition_count:
            raise ValueError(
                "query_mask must contain one valid decision per action: "
                f"actions={transition_count}, "
                f"query_mask={query_mask.shape[0]}."
            )

        # Ignore a possible terminal sentinel at index T.
        query_mask = query_mask[:transition_count]

        # masks[t + 1] == 0 indicates that transition t terminates.
        dones = np.clip(
            1.0 - masks[1:state_count],
            0.0,
            1.0,
        ).astype(np.float32)

        # Current replay contract: every Q replay entry is one complete
        # episode and only its final transition is terminal.
        if np.any(dones[:-1] > 0.5):
            raise ValueError(
                "Q replay episode contains a terminal flag before "
                "its final primitive transition."
            )

        if dones[-1] <= 0.5:
            raise ValueError(
                "The final primitive transition is not terminal "
                "according to masks[T]."
            )

        previous_actions = np.zeros(
            state_count,
            dtype=np.int64,
        )

        # At x_{t+1}, the previous action is the executed action a_t.
        previous_actions[1:] = actions

        has_previous_action = np.ones(
            state_count,
            dtype=np.float32,
        )
        has_previous_action[0] = 0.0

        hold_counts = np.zeros(
            state_count,
            dtype=np.float32,
        )

        for transition_index in range(transition_count):
            if query_mask[transition_index] > 0.5:
                hold_counts[transition_index + 1] = 0.0
            else:
                hold_counts[transition_index + 1] = (
                    hold_counts[transition_index]
                    + 1.0
                )

        if query_mask[0] <= 0.5:
            raise ValueError(
                "The first primitive decision of a complete episode "
                "must query PPO."
            )

        episode_limit = float(policy.episode_limit)

        if episode_limit <= 0.0:
            raise ValueError(
                "policy.episode_limit must be positive."
            )

        state_steps = np.arange(
            state_count,
            dtype=np.float32,
        )

        # Use the fixed task horizon, never the realized episode length.
        remaining_times = np.clip(
            1.0 - state_steps / episode_limit,
            0.0,
            1.0,
        ).astype(np.float32)

        episode_id = int(
            self._get_episode_field(
                episode,
                ["q_episode_id"],
            )
        )

        bootstrap_mask = (
            self._bootstrap_mask_from_episode_id(
                episode_id=episode_id,
                num_heads=policy.q_num_heads,
            )
        )

        # Discounted return-to-go of the whole episode: G_t = r_t + gamma *
        # (1 - d_t) * G_{t+1}. It is used to complete the target of the last
        # transition of a chunk, which is otherwise truncated before the
        # terminal reward.
        mc_returns = np.zeros(transition_count, dtype=np.float32)
        running_return = 0.0
        for transition_index in range(transition_count - 1, -1, -1):
            running_return = (
                float(q_rewards[transition_index])
                + self.q_gamma
                * (1.0 - float(dones[transition_index]))
                * running_return
            )
            mc_returns[transition_index] = running_return

        # next_mc_returns[t] is the return-to-go starting at t + 1, i.e. the
        # value that replaces Q(x_{t+1}, a_t) at the chunk boundary. The last
        # entry is 0 because the terminal transition masks the bootstrap.
        next_mc_returns = np.zeros(transition_count, dtype=np.float32)
        next_mc_returns[:-1] = mc_returns[1:]

        return {
            # State-aligned: T + 1
            "obs": obs,
            "masks": masks,
            "rnn_states_actor": rnn_states_actor,
            "previous_actions": previous_actions,
            "has_previous_action": has_previous_action,
            "hold_counts": hold_counts,
            "remaining_times": remaining_times,

            # Transition-aligned: T
            "actions": actions,
            "q_rewards": q_rewards,
            "dones": dones,
            "query_mask": query_mask,
            "mc_returns": mc_returns,
            "next_mc_returns": next_mc_returns,

            # Metadata
            "length": transition_count,
            "q_episode_id": episode_id,
            "bootstrap_mask": bootstrap_mask,
        }

    def _sample_q_chunk(
        self,
        q_episode: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Sample one recurrent Q chunk.

        Args:
            q_episode:
                Canonical episode returned by
                _build_q_training_episode().

        Returns:
            dict:
                State fields:
                    [burn + train_length + 1, ...]

                Transition fields:
                    [train_length]

                loss_offset:
                    Number of burn-in states before the first optimized
                    current state.
        """
        transition_count = int(
            q_episode["length"]
        )

        train_length = min(
            self.q_chunk_length,
            transition_count,
        )

        max_start = (
            transition_count
            - train_length
        )

        train_start = np.random.randint(
            0,
            max_start + 1,
        )
        train_end = (
            train_start
            + train_length
        )

        burn_start = max(
            0,
            train_start - self.q_burn_in,
        )

        loss_offset = (
            train_start
            - burn_start
        )

        state_slice = slice(
            burn_start,
            train_end + 1,
        )

        transition_slice = slice(
            train_start,
            train_end,
        )

        return {
            "obs": q_episode["obs"][state_slice],
            "masks": q_episode["masks"][state_slice],
            "rnn_states_actor": (
                q_episode["rnn_states_actor"][state_slice]
            ),
            "previous_actions": (
                q_episode["previous_actions"][state_slice]
            ),
            "has_previous_action": (
                q_episode["has_previous_action"][state_slice]
            ),
            "hold_counts": (
                q_episode["hold_counts"][state_slice]
            ),
            "remaining_times": (
                q_episode["remaining_times"][state_slice]
            ),

            "actions": (
                q_episode["actions"][transition_slice]
            ),
            "q_rewards": (
                q_episode["q_rewards"][transition_slice]
            ),
            "dones": (
                q_episode["dones"][transition_slice]
            ),
            "next_mc_returns": (
                q_episode["next_mc_returns"][transition_slice]
            ),

            "loss_offset": loss_offset,
            "train_length": train_length,
            "q_episode_id": q_episode["q_episode_id"],
            "bootstrap_mask": q_episode["bootstrap_mask"],
        }

    @staticmethod
    def _forward_q_chunk(
        network: nn.Module,
        q_inputs: torch.Tensor,
        burn_in: int,
        output_length: int,
        requires_grad: bool,
    ) -> torch.Tensor:
        """
        Forward one recurrent Q member over burn-in and optimized states.

        Args:
            network:
                Recurrent Q member.

            q_inputs:
                Float tensor with shape:
                    [1, burn + L + 1, q_input_dim]

            burn_in:
                Number of prefix states used only to initialize Q GRU state.

            output_length:
                Number of Q states to return after burn-in.

            requires_grad:
                Whether returned values require gradients.

        Returns:
            torch.Tensor:
                Shape [output_length, action_dim].
        """
        hidden = None

        if burn_in > 0:
            with torch.no_grad():
                _, hidden = network(
                    q_inputs[:, :burn_in],
                    hidden=None,
                )

            hidden = hidden.detach()

        if requires_grad:
            values, _ = network(
                q_inputs[
                    :,
                    burn_in : burn_in + output_length,
                ],
                hidden=hidden,
            )
        else:
            with torch.no_grad():
                values, _ = network(
                    q_inputs[
                        :,
                        burn_in : burn_in + output_length,
                    ],
                    hidden=hidden,
                )

        return values[0]

    # =================================================================
    # Q update
    # =================================================================

    @staticmethod
    def _empty_q_info() -> Dict[str, float]:
        """
        Return zero-valued Q optimization diagnostics.
        """
        return {
            "q_loss": 0.0,
            "q_td_loss": 0.0,
            "q_grad_norm": 0.0,
            "q_mean": 0.0,
            "q_target_mean": 0.0,
            "q_updates": 0,
        }

    def q_update(
        self,
        policy: PPOPolicy,
        prepared_episodes: Sequence[Dict[str, Any]],
    ) -> Optional[Dict[str, float]]:
        """
        Perform one composite-policy Q ensemble TD update.

        Args:
            policy:
                PPOPolicy.

                Required internal interfaces:
                    build_q_inputs(...)
                    get_q_action_probs(...)
                    target_gate_query_mask(...)
                    soft_update_q_targets(...)

            prepared_episodes:
                Canonical Q episode dictionaries.

        Returns:
            dict or None:
                Q optimization diagnostics.

        TD target:
            y_t,k =
                r_t
                + (1 - done_t) * gamma_Q
                  * [
                        g(x_{t+1}) * E_pi[Q_target,k(x_{t+1}, a)]
                        + (1 - g(x_{t+1}))
                          * Q_target,k(x_{t+1}, a_t)
                    ]
        """
        if not prepared_episodes:
            return None

        policy.q_ensemble.train()
        policy.q_target_ensemble.eval()
        policy.optimizer_q.zero_grad()

        member_losses: List[List[torch.Tensor]] = [
            []
            for _ in range(policy.q_num_heads)
        ]

        q_means: List[float] = []
        target_means: List[float] = []

        for q_episode in prepared_episodes:
            chunk = self._sample_q_chunk(
                q_episode
            )

            q_inputs = policy.build_q_inputs(
                obs=chunk["obs"][None, ...],
                previous_actions=(
                    chunk["previous_actions"][None, ...]
                ),
                hold_counts=(
                    chunk["hold_counts"][None, ...]
                ),
                remaining_times=(
                    chunk["remaining_times"][None, ...]
                ),
                has_previous_action=(
                    chunk["has_previous_action"][None, ...]
                ),
            )

            actions = torch.as_tensor(
                chunk["actions"],
                dtype=torch.long,
                device=self.device,
            )

            rewards = torch.as_tensor(
                chunk["q_rewards"],
                dtype=torch.float32,
                device=self.device,
            )

            dones = torch.as_tensor(
                chunk["dones"],
                dtype=torch.float32,
                device=self.device,
            )

            offset = int(
                chunk["loss_offset"]
            )
            length = int(
                chunk["train_length"]
            )

            # Correct local state slices after recurrent Q burn-in.
            current_slice = slice(
                offset,
                offset + length,
            )
            next_slice = slice(
                offset + 1,
                offset + length + 1,
            )

            next_obs = chunk["obs"][next_slice]

            next_actor_rnn = (
                chunk["rnn_states_actor"][next_slice]
            )

            next_masks = chunk["masks"][next_slice]

            next_previous_actions = (
                chunk["previous_actions"][next_slice]
            ).astype(np.int64)

            next_has_previous_action = (
                chunk["has_previous_action"][next_slice]
            )

            next_hold_counts = (
                chunk["hold_counts"][next_slice]
            )

            # Bellman alignment:
            # previous action in x_{t+1} must equal executed a_t.
            if not np.array_equal(
                next_previous_actions,
                chunk["actions"].astype(np.int64),
            ):
                raise ValueError(
                    "Q transition alignment error: previous action "
                    "at x_{t+1} must equal action a_t."
                )

            # Current online PPO actor supplies pi(a | h_{t+1}).
            # PPO does not receive gradients from the Q loss.
            with torch.no_grad():
                next_action_probs = (
                    policy.get_q_action_probs(
                        obs=next_obs,
                        rnn_states_actor=next_actor_rnn,
                        masks=next_masks,
                    )
                ).to(**self.tpdv)

            expected_probability_shape = (
                length,
                policy.action_dim,
            )

            if tuple(next_action_probs.shape) != (
                expected_probability_shape
            ):
                raise ValueError(
                    "get_q_action_probs returned invalid shape: "
                    f"expected {expected_probability_shape}, "
                    f"got {tuple(next_action_probs.shape)}."
                )

            target_next_values = []

            for target_q in policy.q_target_ensemble:
                # Output current states and their next states.
                target_values = self._forward_q_chunk(
                    network=target_q,
                    q_inputs=q_inputs,
                    burn_in=offset,
                    output_length=length + 1,
                    requires_grad=False,
                )

                target_next_values.append(
                    target_values[1 : length + 1]
                )

            # [K_Q, L, action_dim]
            target_next_values = torch.stack(
                target_next_values,
                dim=0,
            )

            # PPO-query branch:
            # sum_a pi(a | h_{t+1}) Q_k(x_{t+1}, a)
            query_values = torch.sum(
                target_next_values
                * next_action_probs.unsqueeze(0),
                dim=-1,
            )

            # Hold branch:
            # Q_k(x_{t+1}, a_t)
            hold_action_indices = actions.view(
                1,
                length,
                1,
            ).expand(
                policy.q_num_heads,
                -1,
                -1,
            )

            hold_values = target_next_values.gather(
                dim=-1,
                index=hold_action_indices,
            ).squeeze(-1)

            criticalities = (
                query_values
                - hold_values
            )

            criticality_mean = (
                criticalities.mean(dim=0)
            )

            criticality_std = (
                criticalities.std(
                    dim=0,
                    unbiased=False,
                )
            )

            gate_scores = (
                criticality_mean
                + policy.q_beta
                * criticality_std
            ).detach().cpu().numpy()

            if getattr(
                policy,
                "use_composite_policy_target",
                True,
            ):
                nominal_query_mask = (
                    policy.target_gate_query_mask(
                        obs=next_obs,
                        previous_actions=next_previous_actions,
                        hold_counts=next_hold_counts,
                        gate_scores=gate_scores,
                        has_previous_action=(
                            next_has_previous_action > 0.5
                        ),
                    )
                )
            else:
                # PPO-only target ablation.
                nominal_query_mask = np.ones(
                    length,
                    dtype=np.bool_,
                )

            nominal_query_mask = torch.as_tensor(
                nominal_query_mask,
                dtype=torch.bool,
                device=self.device,
            ).reshape(-1)

            if nominal_query_mask.shape[0] != length:
                raise ValueError(
                    "target_gate_query_mask must return shape [L], "
                    f"got {tuple(nominal_query_mask.shape)}."
                )

            bootstrap_mask = np.asarray(
                chunk["bootstrap_mask"],
                dtype=np.bool_,
            )

            for member_id, online_q in enumerate(
                policy.q_ensemble
            ):
                if not bootstrap_mask[member_id]:
                    continue

                online_values = self._forward_q_chunk(
                    network=online_q,
                    q_inputs=q_inputs,
                    burn_in=offset,
                    output_length=length,
                    requires_grad=True,
                )

                q_current = online_values.gather(
                    dim=-1,
                    index=actions.unsqueeze(-1),
                ).squeeze(-1)

                next_state_value = torch.where(
                    nominal_query_mask,
                    query_values[member_id],
                    hold_values[member_id],
                )

                if self.use_chunk_tail_return:
                    # Complete the truncated tail: replace the bootstrap of
                    # the final transition with the discounted return-to-go of
                    # the stored episode tail. This is what makes the terminal
                    # reward reach the chunk at all.
                    tail_return = torch.as_tensor(
                        chunk["next_mc_returns"],
                        dtype=next_state_value.dtype,
                        device=self.device,
                    ).reshape(-1)

                    if tail_return.shape[0] != next_state_value.shape[0]:
                        raise ValueError(
                            "next_mc_returns must match the chunk length: "
                            f"{tail_return.shape[0]} vs "
                            f"{next_state_value.shape[0]}."
                        )

                    next_state_value = next_state_value.clone()
                    if self.q_tail_mix_alpha >= 1.0:
                        next_state_value[-1] = tail_return[-1]
                    elif self.q_tail_mix_alpha > 0.0:
                        # Blend the TD bootstrap with the MC tail:
                        #   (1 - alpha) * Qbar(x_{t+1}, a_t) + alpha * G_{t+1}
                        next_state_value[-1] = (
                            (1.0 - self.q_tail_mix_alpha)
                            * next_state_value[-1]
                            + self.q_tail_mix_alpha * tail_return[-1]
                        )
                    # alpha == 0 keeps the pure TD bootstrap.

                td_target = (
                    rewards
                    + (1.0 - dones)
                    * self.q_gamma
                    * next_state_value
                )

                td_loss = nn.functional.mse_loss(
                    q_current,
                    td_target.detach(),
                    reduction="mean",
                )

                # Each sampled episode contributes one mean chunk loss.
                member_losses[member_id].append(
                    td_loss
                )

                q_means.append(
                    q_current.detach().mean().item()
                )

                target_means.append(
                    td_target.detach().mean().item()
                )

        active_member_losses = [
            torch.stack(losses).mean()
            for losses in member_losses
            if losses
        ]

        if not active_member_losses:
            return None

        total_loss = torch.stack(
            active_member_losses
        ).mean()

        total_loss.backward()

        if self.use_max_grad_norm:
            q_grad_norm = nn.utils.clip_grad_norm_(
                policy.q_ensemble.parameters(),
                self.q_max_grad_norm,
            ).item()
        else:
            q_grad_norm = get_gard_norm(
                policy.q_ensemble.parameters()
            )

        policy.optimizer_q.step()
        policy.soft_update_q_targets()

        self.q_update_counter += 1

        return {
            "q_loss": float(
                total_loss.detach().item()
            ),
            "q_td_loss": float(
                total_loss.detach().item()
            ),
            "q_grad_norm": float(q_grad_norm),
            "q_mean": (
                float(np.mean(q_means))
                if q_means
                else 0.0
            ),
            "q_target_mean": (
                float(np.mean(target_means))
                if target_means
                else 0.0
            ),
            "q_updates": 1,
        }

    def update_q(
        self,
        policy: PPOPolicy,
        q_replay_buffer: Union[
            ReplayBuffer,
            List[ReplayBuffer],
        ],
    ) -> Dict[str, float]:
        """
        Execute one Q optimization cycle from the dedicated FIFO replay.

        Args:
            policy:
                PPOPolicy.

            q_replay_buffer:
                Dedicated Q episode replay.

        Returns:
            dict:
                Q diagnostics averaged over successful optimizer steps.

        Processing order:
            1. Read all CPU episode references.
            2. Filter by q_episode_id age.
            3. Sample episodes.
            4. Canonicalize only sampled episodes.
            5. Sample one recurrent chunk per episode.
            6. Transfer only sampled chunk tensors to CUDA.
        """
        zero_info = self._empty_q_info()

        if not self.use_q_critic:
            return zero_info

        all_episodes = self._collect_q_episode_pool(
            q_replay_buffer
        )

        recent_episodes = (
            self._filter_recent_q_episodes(
                all_episodes
            )
        )

        if not recent_episodes:
            return zero_info

        totals = self._empty_q_info()

        episode_batch_size = min(
            self.q_episode_batch_size,
            len(recent_episodes),
        )

        for _ in range(
            self.q_updates_per_train
        ):
            sampled_indices = np.random.choice(
                len(recent_episodes),
                size=episode_batch_size,
                replace=False,
            )

            prepared_batch = []

            for sampled_index in sampled_indices:
                prepared_episode = (
                    self._build_q_training_episode(
                        policy,
                        recent_episodes[
                            int(sampled_index)
                        ],
                    )
                )

                if prepared_episode is not None:
                    prepared_batch.append(
                        prepared_episode
                    )

            if not prepared_batch:
                continue

            update_info = self.q_update(
                policy,
                prepared_batch,
            )

            if update_info is None:
                continue

            for key, value in update_info.items():
                totals[key] += value

        update_count = int(
            totals["q_updates"]
        )

        if update_count > 0:
            for key in (
                "q_loss",
                "q_td_loss",
                "q_grad_norm",
                "q_mean",
                "q_target_mean",
            ):
                totals[key] /= update_count

        return totals

    # Compatibility alias for callers using the previous method name.
    def train_q(
        self,
        policy: PPOPolicy,
        q_replay_buffer: Union[
            ReplayBuffer,
            List[ReplayBuffer],
        ],
    ) -> Dict[str, float]:
        """
        Backward-compatible alias of update_q().
        """
        return self.update_q(
            policy,
            q_replay_buffer,
        )

    # =================================================================
    # Backward-compatible coordinated entry
    # =================================================================

    def train(
        self,
        policy: PPOPolicy,
        rollout_buffer,
        q_replay_buffer=None,
    ):
        """
        PPO is updated every call.
        Q is updated every q_update_interval calls.
        """
        if q_replay_buffer is None:
            q_replay_buffer = rollout_buffer

        if hasattr(policy, "use_training_context"):
            policy.use_training_context()

        ppo_info = self.update_ppo(
            policy,
            rollout_buffer,
        )

        if hasattr(rollout_buffer, "after_ppo_update"):
            buffers = (
                [rollout_buffer]
                if isinstance(rollout_buffer, ReplayBuffer)
                else list(rollout_buffer)
            )

            for buffer in buffers:
                buffer.after_ppo_update()

        completed_cycle = self.train_counter + 1

        should_update_q = (
            self.use_q_critic
            and completed_cycle % self.q_update_interval == 0
        )

        if should_update_q:
            q_info = self.update_q(
                policy,
                q_replay_buffer,
            )
        else:
            q_info = self._empty_q_info()

        self.train_counter = completed_cycle

        return {
            **ppo_info,
            **q_info,
        }

    # =================================================================
    # Experiment episode metrics
    # =================================================================

    @staticmethod
    def summarize_episode_metrics(
        episode: Dict[str, Any],
    ) -> Dict[str, Union[int, float]]:
        """
        Compute directly measurable experiment metrics for one episode.

        Args:
            episode:
                Required fields:
                    query_mask: [T] or [T + 1]
                    actions: [T, 1]
                    terminal_utility: scalar
                    win: scalar

                Optional:
                    q_episode_id: scalar

        Returns:
            dict:
                primitive_steps
                query_count
                hold_step_count
                query_ratio
                queries_per_episode
                mean_persistence_length
                terminal_utility
                win
        """
        actions = PPOTrainer._time_scalar(
            episode["actions"],
            "actions",
        )

        primitive_steps = int(
            actions.shape[0]
        )

        query_mask = PPOTrainer._time_scalar(
            episode["query_mask"],
            "query_mask",
        )

        if query_mask.shape[0] < primitive_steps:
            raise ValueError(
                "query_mask is shorter than actions."
            )

        query_mask = query_mask[
            :primitive_steps
        ]

        query_count = int(
            (query_mask > 0.5).sum()
        )

        hold_step_count = (
            primitive_steps
            - query_count
        )

        return {
            "q_episode_id": int(
                episode.get(
                    "q_episode_id",
                    -1,
                )
            ),
            "primitive_steps": primitive_steps,
            "query_count": query_count,
            "hold_step_count": hold_step_count,
            "query_ratio": (
                query_count / primitive_steps
                if primitive_steps > 0
                else 0.0
            ),
            "queries_per_episode": query_count,
            "mean_persistence_length": (
                hold_step_count / query_count
                if query_count > 0
                else 0.0
            ),
            "terminal_utility": float(
                episode["terminal_utility"]
            ),
            "win": int(episode["win"]),
        }



