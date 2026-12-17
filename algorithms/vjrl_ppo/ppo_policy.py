
from .ppo_critic import PPOCritic
import torch
import copy
import math
from torch.utils.data import Dataset, DataLoader
import torch.optim as optim
# from torch.distributions import Normal
import numpy as np
from ..utils.utils import check
import torch.nn as nn
import torch.nn.functional as F
from torch.optim.lr_scheduler import CosineAnnealingLR
from torch.distributions import Categorical
from ..utils.mlp import MLPBase
from ..utils.gru import GRULayer
from ..utils.act import ACTLayer


class PPOPolicy:
    def __init__(self, args, obs_space, act_space, global_state_space=None, device=torch.device("cpu")):
        self.tpdv = dict(dtype=torch.float32, device=device)
        self.args = args
        self.device = device
        self.rollout_num = args.n_rollout_threads
        self.max_train_steps = int(args.search_terminating_steps) if args.hyperparameter_search else int(args.num_env_steps)

        # optimizer config
        self.lr_decay_type = args.lr_decay_type
        self.maximum_reward_value = args.maximum_reward_value
        self.lr = args.lr
        self.lr_a = args.lr_a
        self.lr_c = args.lr_c
        self.l2_regular_ratio = args.l2_regular_ratio
        self.obs_space = obs_space
        self.act_space = act_space
        self.obs_dim = self.obs_space.shape[0]

        # Actor / Critic
        self.actor = GateCompatiblePPOActor(
            args,
            self.obs_space,
            self.act_space,
            self.device,
        )
        self.critic = PPOCritic(args, self.obs_space, self.device)

        if not hasattr(act_space, "n"):
            raise NotImplementedError(
                "The Q-gate implementation requires a discrete action space."
            )
        self.action_dim = int(act_space.n)

        # =============================================================
        # Q ensemble configuration
        # =============================================================
        self.use_q_critic = getattr(args, "use_q_critic", True)
        self.q_num_heads = getattr(args, "q_num_heads", 3)
        self.q_hidden_dim = getattr(args, "q_hidden_dim", 128)
        self.q_feature_dim = getattr(args, "q_feature_dim", 128)
        self.q_lr = getattr(args, "q_lr", 1e-4)
        self.q_optimizer_eps = getattr(args, "q_optimizer_eps", 1e-5)
        self.q_target_tau = getattr(args, "q_target_tau", 0.005)

        self.q_input_dim = self.obs_dim + self.action_dim + 2

        # Explicitly reject unsupported configurations
        if getattr(args, "use_prior", False):
            raise NotImplementedError(
                "VJRL PPO currently requires use_prior=False."
            )
        if getattr(args, "use_recurrent_policy", False):
            raise NotImplementedError(
                "VJRL PPO currently requires use_recurrent_policy=False."
            )
        self.use_recurrent_policy = False
        self.use_prior = False

        self.q_ensemble = nn.ModuleList(
            [
                RecurrentDiscreteQ(
                    input_dim=self.q_input_dim,
                    action_dim=self.action_dim,
                    hidden_dim=self.q_hidden_dim,
                    feature_dim=self.q_feature_dim,
                )
                for _ in range(self.q_num_heads)
            ]
        ).to(self.device)

        self.q_target_ensemble = copy.deepcopy(self.q_ensemble).to(self.device)
        for network in self.q_target_ensemble:
            network.requires_grad_(False)
            network.eval()

        self.optimizer_q = torch.optim.Adam(
            self.q_ensemble.parameters(),
            lr=self.q_lr,
            eps=self.q_optimizer_eps,
            weight_decay=self.l2_regular_ratio,
        )

        # =============================================================
        # Gate configuration (single-stage quantile gating)
        # =============================================================
        # There are no training stages and no hold-budget cap. The gate is a
        # pure quantile rule evaluated at every primitive step:
        #
        #     s_t   = criticality_mean + beta * criticality_std
        #     tau_t = Quantile_{1 - p_t}(window of ALL gate scores)
        #     query <=> s_t > tau_t
        #
        # p_t is the only quantity that controls how often PPO is queried.
        # The score window is a cold-start mechanism: until enough scores
        # have been observed, tau_t = -inf, i.e. implicit full-query warm-up.

        # Uncertainty (ensemble disagreement) weight. beta > 0 biases the
        # gate towards querying when the ensemble is unreliable.
        self.q_beta = getattr(args, "q_beta", 1.0)

        # Composite (query/hold) gate inside the Q TD target. False is the
        # "PPO-only target" ablation: the bootstrap always takes the query
        # branch E_pi[Q] and ignores the hold branch.
        self.use_composite_policy_target = bool(
            getattr(args, "use_composite_policy_target", True)
        )

        # Fixed audit probability. Audit turns a gate-hold into a query and
        # therefore keeps the hold branch covered during training.
        # 0.03 sits in the recommended 0.02 .. 0.05 band: large enough to keep
        # the hold branch covered, small enough not to distort the query
        # budget (the realised query ratio becomes p_t + eps * (1 - p_t)).
        self.q_audit_prob = float(getattr(args, "q_audit_prob", 0.02))

        # Hard brake on the hold run length. This is a safety fallback, not a
        # frequent event: with p_min = 0.05 the mean hold run is roughly
        # 1 / 0.08 ~ 13 steps, so 100 steps only fires on pathological
        # agreement of the gate.
        self.q_k_max = max(
            0,
            int(getattr(args, "q_k_max", getattr(args, "q_max_query_age", 100))),
        )

        # Sliding window of gate scores. It stores every evaluated state,
        # not only the queried ones, so the quantile is not
        # selection-biased.
        self.q_gate_window_size = max(
            2,
            int(getattr(args, "q_gate_window_size", 10000)),
        )
        self.q_gate_window_min = min(
            max(
                1,
                int(
                    getattr(
                        args,
                        "q_gate_window_min",
                        self.q_gate_window_size // 2,
                    )
                ),
            ),
            self.q_gate_window_size,
        )

        # Target query ratio schedule: cosine annealing from
        # q_query_ratio_start down to q_query_ratio_min over the first
        # q_gate_anneal_ratio of the planned training budget.
        self.q_query_ratio_start = float(
            getattr(args, "q_query_ratio_start", 1.0)
        )
        self.q_query_ratio_min = float(
            getattr(args, "q_query_ratio_min", 0.02)
        )
        self.q_gate_anneal_ratio = float(
            getattr(args, "q_gate_anneal_ratio", 0.25)
        )

        anneal_steps_arg = int(
            getattr(args, "q_gate_anneal_steps", 0)
        )
        self.q_gate_anneal_steps = (
            anneal_steps_arg
            if anneal_steps_arg > 0
            else max(
                1,
                int(self.max_train_steps * self.q_gate_anneal_ratio),
            )
        )

        # Runtime gate state.
        # Number of training primitive decisions seen so far (drives p_t).
        self.q_gate_decision_total = 0
        # Current target query ratio p_t.
        self.q_query_ratio = self.q_query_ratio_start
        # Current quantile threshold tau_t (-inf during cold start).
        self.q_tau_current = -np.inf

        self._gate_score_buffer = np.full(
            self.q_gate_window_size,
            -np.inf,
            dtype=np.float64,
        )
        self._gate_score_count = 0
        self._gate_score_pos = 0

        # Read-only maturity diagnostics (reported by the runner):
        # 0 = window cold start / full query, 1 = annealing, 2 = steady.
        self.q_gate_stage = 0
        self.q_gate_ready = False

        self.q_hold_count_norm = float(max(1, self.q_k_max))
        self.episode_limit = float(max(1, getattr(args, "episode_length", 3500)))

        # =============================================================
        # Per-environment execution contexts (train / eval)
        # =============================================================
        self.train_context = ExecutionContext(
            rollout_num=self.rollout_num,
            q_num_heads=self.q_num_heads,
            q_hidden_dim=self.q_hidden_dim,
            device=self.device,
        )
        self.eval_context = ExecutionContext(
            rollout_num=self.rollout_num,
            q_num_heads=self.q_num_heads,
            q_hidden_dim=self.q_hidden_dim,
            device=self.device,
        )
        self.active_context_name = "train"

        # Compatibility aliases removed; all access must go through
        # execution_context.

        self.last_gate_info = None

        # Gate diagnostics accumulated over the current training rollout.
        # Consumed (and reset) by the runner through pop_gate_metrics().
        self._gate_stats_reset()

        # =============================================================
        # Optimizers
        # =============================================================
        if args.optimizer_name == "Adam":
            self.optimizer_actor = torch.optim.Adam(
                self.actor.parameters(), lr=self.lr_a,
                eps=args.set_optimizer_parser1, weight_decay=self.l2_regular_ratio,
            )
            self.optimizer_critic = torch.optim.Adam(
                self.critic.parameters(), lr=self.lr_c,
                eps=args.set_optimizer_parser1, weight_decay=self.l2_regular_ratio,
            )
        else:
            raise NotImplementedError(f"unknown optimizer name {args.optimizer_name}")

        # =============================================================
        # Observation / expert-rule tables (unchanged)
        # =============================================================
        if obs_space.shape[0] == 77:
            # ... (keep exactly as before)
            pass
        elif obs_space.shape[0] == 28:
            # ... (keep exactly as before)
            pass
        else:
            raise NotImplementedError

        self.buffer_size = args.buffer_size


        if obs_space.shape[0] == 77:  # 1v1 shoot missile single norm obs len type 1
            self.state_division_table = {
                                         0: [-150, -120, -90, -60, -30, 30, 60, 90, 120, 150],
                                         1: [30, 60, 90, 120, 150],
                                         2: [10000, 15000, 20000, 30000, 45000, 60000, 75000, 90000, 105000, 130000, 145000],
                                         3: [3000, 4000, 5000, 6500, 8000, 10000, 11000],
                                         4: [150, 180, 240, 300, 330, 370, 400],
                                         5: [3000, 4000, 5000, 6500, 8000, 10000, 11000],
                                         6: [150, 180, 240, 300, 330, 370, 400],
                                         7: [-30, 30],
                                         8: [-30, 30],
                                         9: [0.5, 3.5],
                                         10: [1],
                                         11: [1],
                                         12: [1],
                                         13: [1],
                                         14: [1],
                                         15: [1],
                                         16: [1],
                                         17: [1],
                                         18: [1],
                                         19: [1],
                                         20: [1],
                                         21: [1],
                                         22: [1],
                                         23: [1],
                                         24: [1],
                                         25: [1],
                                         26: [-1, 1],
                                         27: [105000, 115000],
                                        }
            #  state-vector layout (index: meaning): 0 relative azimuth, 1 horizontal aspect angle, 2 own-enemy range,
            #  3 ego altitude, 4 ego speed (m/s), 5 enemy altitude, 6 enemy speed (m/s), 7 enemy vertical speed,
            #  8 ego vertical speed, 9 radar detection, 10/11 missile #1 present/locked, ..., 24/25 missile #8 present/locked,
            #  26 missile warning, 27 distance to the battle centre
            self.state_select_index = np.array([20, 24, 22, 7, 11, 25, 23, 26, 10, 19, 29, 31, 33, 35, 37, 39, 41, 43, 45, 47, 49, 51, 53,
                                       55, 57, 59, 60, 5])
            self.state_recover_scale = np.array([180, 180, 50000, 2000, 300, 2000, 300, 300, 300, 1, 50000, 10, 50000, 10, 50000, 10, 50000, 10, 50000, 10,
                                                 50000, 10, 50000, 10, 50000, 10, 1e6, 50000])
            self.leaf_num = np.zeros(self.rollout_num)


    @property
    def execution_context(self):
        if self.active_context_name == "train":
            return self.train_context
        if self.active_context_name == "eval":
            return self.eval_context
        raise RuntimeError(f"Unknown active context name: {self.active_context_name}")

    def use_training_context(self):
        """Activate the training execution context."""
        self.active_context_name = "train"

    def use_evaluation_context(self):
        """Activate the evaluation execution context."""
        self.active_context_name = "eval"

    def reset_execution_context(self, name=None):
        """
        Fully reset one execution context.

        Args:
            name: ``"train"``, ``"eval"``, or ``None`` (current active context).
        """
        if name is None:
            name = self.active_context_name
        if name == "train":
            self.train_context = ExecutionContext(
                rollout_num=self.rollout_num,
                q_num_heads=self.q_num_heads,
                q_hidden_dim=self.q_hidden_dim,
                device=self.device,
            )
        elif name == "eval":
            self.eval_context = ExecutionContext(
                rollout_num=self.rollout_num,
                q_num_heads=self.q_num_heads,
                q_hidden_dim=self.q_hidden_dim,
                device=self.device,
            )
        else:
            raise ValueError(f"Unknown execution context name: {name}")


    def build_q_inputs(
        self,
        obs,
        previous_actions,
        hold_counts,
        remaining_times,
        has_previous_action=None,
    ) -> torch.Tensor:
        """
        Construct recurrent Q/gate input from deployment-available data.

        Args:
            obs:
                np.ndarray or torch.Tensor.

                Step shape:
                    [B, obs_dim]

                Sequence shape:
                    [B, L, obs_dim]

            previous_actions:
                Integer action indices.

                Step shape:
                    [B] or [B, 1]

                Sequence shape:
                    [B, L] or [B, L, 1]

            hold_counts:
                Number of consecutive held primitive steps already executed
                since the most recent actual PPO query.

                Step shape:
                    [B] or [B, 1]

                Sequence shape:
                    [B, L] or [B, L, 1]

            remaining_times:
                Normalized remaining task time in [0, 1].

                Step shape:
                    [B] or [B, 1]

                Sequence shape:
                    [B, L] or [B, L, 1]

            has_previous_action:
                Optional binary indicator.

                Step shape:
                    [B] or [B, 1]

                Sequence shape:
                    [B, L] or [B, L, 1]

                When zero, the previous-action one-hot vector is replaced
                with an all-zero vector.

        Returns:
            torch.FloatTensor:

                Step shape:
                    [B, obs_dim + action_dim + 2]

                Sequence shape:
                    [B, L, obs_dim + action_dim + 2]

                Feature order:
                    [
                        obs,
                        previous_action_onehot,
                        normalized_hold_count,
                        normalized_remaining_time,
                    ]
        """
        obs = check(obs).to(**self.tpdv)

        if obs.dim() not in (2, 3):
            raise ValueError(
                "obs must have shape [B, obs_dim] or "
                f"[B, L, obs_dim], got {tuple(obs.shape)}."
            )

        if obs.shape[-1] != self.obs_dim:
            raise ValueError(
                f"Expected obs dimension {self.obs_dim}, "
                f"got {obs.shape[-1]}."
            )

        expected_prefix = tuple(obs.shape[:-1])

        def to_index_feature(
            value,
            name,
        ) -> torch.Tensor:
            tensor = torch.as_tensor(
                value,
                dtype=torch.long,
                device=self.device,
            )

            if (
                tensor.dim() == obs.dim()
                and tensor.shape[-1] == 1
            ):
                tensor = tensor.squeeze(-1)

            if tuple(tensor.shape) != expected_prefix:
                raise ValueError(
                    f"{name} must have shape {expected_prefix} "
                    f"or {expected_prefix + (1,)}, "
                    f"got {tuple(tensor.shape)}."
                )

            return tensor

        def to_scalar_feature(
            value,
            name,
        ) -> torch.Tensor:
            tensor = torch.as_tensor(
                value,
                dtype=torch.float32,
                device=self.device,
            )

            if (
                tensor.dim() == obs.dim()
                and tensor.shape[-1] == 1
            ):
                tensor = tensor.squeeze(-1)

            if tuple(tensor.shape) != expected_prefix:
                raise ValueError(
                    f"{name} must have shape {expected_prefix} "
                    f"or {expected_prefix + (1,)}, "
                    f"got {tuple(tensor.shape)}."
                )

            return tensor.unsqueeze(-1)

        previous_actions = to_index_feature(
            previous_actions,
            "previous_actions",
        )

        if torch.any(previous_actions < 0) or torch.any(
            previous_actions >= self.action_dim
        ):
            raise ValueError(
                "previous_actions contains an invalid action index."
            )

        previous_action_onehot = F.one_hot(
            previous_actions,
            num_classes=self.action_dim,
        ).to(dtype=torch.float32)

        if has_previous_action is not None:
            previous_action_mask = to_scalar_feature(
                has_previous_action,
                "has_previous_action",
            )

            previous_action_mask = torch.clamp(
                previous_action_mask,
                min=0.0,
                max=1.0,
            )

            previous_action_onehot = (
                previous_action_onehot
                * previous_action_mask
            )

        hold_feature = to_scalar_feature(
            hold_counts,
            "hold_counts",
        )

        hold_feature = torch.clamp(
            hold_feature
            / self.q_hold_count_norm,
            min=0.0,
            max=1.0,
        )

        remaining_feature = to_scalar_feature(
            remaining_times,
            "remaining_times",
        )

        remaining_feature = torch.clamp(
            remaining_feature,
            min=0.0,
            max=1.0,
        )

        q_inputs = torch.cat(
            [
                obs,
                previous_action_onehot,
                hold_feature,
                remaining_feature,
            ],
            dim=-1,
        )

        if q_inputs.shape[-1] != self.q_input_dim:
            raise RuntimeError(
                "Constructed Q input dimension does not match "
                f"q_input_dim: expected {self.q_input_dim}, "
                f"got {q_inputs.shape[-1]}."
            )

        return q_inputs

    def reset_rollout_states(self, masks):
        """
        Reset internal gate/Q history for terminated parallel environments,
        using the active execution context.

        Args:
            masks: np.ndarray or torch.Tensor [N] or [N, 1].
        """
        masks_np = np.asarray(masks).reshape(-1)
        reset_indices = np.flatnonzero(masks_np < 0.5)
        if reset_indices.size == 0:
            return

        context = self.execution_context
        context.has_last_action[reset_indices] = False
        context.hold_counts[reset_indices] = 0
        context.action_ages[reset_indices] = 0
        context.episode_steps[reset_indices] = 0

        if context.last_actions is not None:
            torch_indices = torch.as_tensor(
                reset_indices, dtype=torch.long, device=self.device
            )
            context.last_actions[torch_indices] = 0

        for hidden_state in context.q_target_rnn_states:
            hidden_state[:, reset_indices, :] = 0.0


    # =================================================================
    # Single-stage quantile gate
    # =================================================================

    def _query_ratio_schedule(self) -> float:
        """
        Current target query ratio ``p_t`` (cosine annealing).

        ``p_t`` starts at ``q_query_ratio_start`` (full query) and decays
        to ``q_query_ratio_min`` over the first ``q_gate_anneal_steps``
        training decisions, then stays constant.
        """
        progress = min(
            1.0,
            float(self.q_gate_decision_total)
            / float(max(1, self.q_gate_anneal_steps)),
        )

        return float(
            self.q_query_ratio_min
            + 0.5
            * (self.q_query_ratio_start - self.q_query_ratio_min)
            * (1.0 + np.cos(np.pi * progress))
        )

    def _append_gate_scores(self, scores) -> None:
        """
        Append a batch of gate scores to the sliding window.

        The window is a fixed-size ring buffer; every gate-evaluated state
        is stored, independently of the query/hold decision taken there.
        """
        scores = np.asarray(scores, dtype=np.float64).reshape(-1)
        n = scores.size

        if n == 0:
            return

        capacity = self.q_gate_window_size

        if n >= capacity:
            self._gate_score_buffer[:] = scores[-capacity:]
            self._gate_score_count = capacity
            self._gate_score_pos = 0
            return

        positions = (
            self._gate_score_pos + np.arange(n)
        ) % capacity

        self._gate_score_buffer[positions] = scores

        self._gate_score_pos = int(
            (self._gate_score_pos + n) % capacity
        )
        self._gate_score_count = min(
            capacity,
            self._gate_score_count + n,
        )

    def _quantile_gate_tau(self) -> float:
        """
        Threshold ``tau_t = Quantile_{1 - p_t}(window)``.

        Returns ``-inf`` during the cold start (window has fewer than
        ``q_gate_window_min`` samples) and whenever ``p_t >= 1``, both of
        which mean "query every state".
        """
        if not self.use_q_critic:
            # Without a Q critic there is no criticality signal: stay on the
            # full-query (pure PPO) behaviour instead of holding blindly.
            return -np.inf

        if self._gate_score_count < self.q_gate_window_min:
            return -np.inf

        if self.q_query_ratio >= 1.0:
            # p_t == 1 means full query; -inf avoids holding on score ties
            # at the window minimum.
            return -np.inf

        level = 1.0 - max(float(self.q_query_ratio), 1e-6)

        values = self._gate_score_buffer[: self._gate_score_count]

        return float(np.quantile(values, level))

    def _update_gate_state(self, gate_scores, n_envs: int) -> None:
        """
        Advance ``p_t``, the score window and ``tau_t``.

        Only called on training rollouts. Evaluation reuses the frozen
        ``q_tau_current`` so that it can neither shift the threshold nor
        contaminate the score window.
        """
        self.q_query_ratio = self._query_ratio_schedule()

        self._append_gate_scores(gate_scores)

        self.q_tau_current = self._quantile_gate_tau()

        self.q_gate_decision_total += int(n_envs)

        if self._gate_score_count < self.q_gate_window_min:
            # Cold start: implicit full-query warm-up.
            self.q_gate_stage = 0
            self.q_gate_ready = False
        elif self.q_gate_decision_total < self.q_gate_anneal_steps:
            # p_t is still annealing.
            self.q_gate_stage = 1
            self.q_gate_ready = True
        else:
            # p_t has reached q_query_ratio_min.
            self.q_gate_stage = 2
            self.q_gate_ready = True

    def gate_summary(self) -> dict:
        """
        Return the instantaneous gate state (for diagnostics only).
        """
        return {
            "p_t": float(self.q_query_ratio),
            "tau_t": float(self.q_tau_current),
            "window_count": int(self._gate_score_count),
            "window_size": int(self.q_gate_window_size),
            "decision_total": int(self.q_gate_decision_total),
            "anneal_steps": int(self.q_gate_anneal_steps),
        }

    # =================================================================
    # Gate diagnostics
    # =================================================================

    def _gate_stats_reset(self):
        """Reset the accumulated training-side gate statistics."""
        self._gate_stats = {}
        self._gate_score_min = np.inf
        self._gate_score_max = -np.inf
        self._gate_hold_count_max = 0.0

    def _gate_stats_add(self, name, total):
        """Accumulate a summed quantity under ``name``."""
        self._gate_stats[name] = (
            self._gate_stats.get(name, 0.0) + float(total)
        )

    @torch.no_grad()
    def _accumulate_gate_metrics(self, n_envs: int) -> None:
        """
        Accumulate one rollout step of gate diagnostics.

        Only training rollouts (``training=True``) call this method, so the
        evaluation context never contaminates the reported statistics.
        """
        info = self.last_gate_info

        if info is None or n_envs <= 0:
            return

        query_mask = np.asarray(
            info["actual_query_mask"], dtype=np.float64
        ).reshape(-1)
        audit_mask = np.asarray(
            info["audit_mask"], dtype=np.float64
        ).reshape(-1)
        candidate_hold_mask = np.asarray(
            info["candidate_hold_mask"], dtype=np.float64
        ).reshape(-1)

        query_count = float(query_mask.sum())

        self._gate_stats_add("decisions", n_envs)
        self._gate_stats_add("queries", query_count)
        self._gate_stats_add("holds", n_envs - query_count)
        self._gate_stats_add("audits", float(audit_mask.sum()))
        self._gate_stats_add(
            "candidate_holds", float(candidate_hold_mask.sum())
        )

        for name, key in (
            ("force_first", "force_first_action_mask"),
            ("force_kmax", "force_kmax_mask"),
            ("safety", "safety_query_mask"),
            ("support", "support_query_mask"),
            ("ood", "ood_query_mask"),
            ("window_cold", "window_cold_mask"),
            ("rule", "rule_query_mask"),
        ):
            self._gate_stats_add(
                name,
                float(
                    np.asarray(
                        info[key], dtype=np.float64
                    ).reshape(-1).sum()
                ),
            )

        # Target query ratio and threshold of this rollout step. tau_t is
        # -inf during the cold start, so only finite values are averaged.
        self._gate_stats_add(
            "p_target_sum", float(self.q_query_ratio) * n_envs
        )

        tau = float(self.q_tau_current)
        if np.isfinite(tau):
            self._gate_stats_add("tau_sum", tau * n_envs)
            self._gate_stats_add("tau_finite", n_envs)

        gate_scores = np.asarray(
            info["gate_score"], dtype=np.float64
        ).reshape(-1)

        if gate_scores.size > 0:
            self._gate_stats_add("score_sum", gate_scores.sum())
            self._gate_stats_add(
                "score_sq_sum", np.square(gate_scores).sum()
            )
            self._gate_score_min = min(
                self._gate_score_min, float(gate_scores.min())
            )
            self._gate_score_max = max(
                self._gate_score_max, float(gate_scores.max())
            )

        for name, key in (
            ("criticality_sum", "criticality_mean"),
            ("criticality_std_sum", "criticality_std"),
            ("query_value_sum", "query_value_mean"),
            ("hold_value_sum", "hold_value_mean"),
            ("hold_count_sum", "hold_counts"),
            ("action_age_sum", "action_ages"),
        ):
            values = np.asarray(
                info[key], dtype=np.float64
            ).reshape(-1)
            if values.size > 0:
                self._gate_stats_add(name, values.sum())

        hold_counts = np.asarray(
            info["hold_counts"], dtype=np.float64
        ).reshape(-1)

        if hold_counts.size > 0:
            self._gate_hold_count_max = max(
                getattr(self, "_gate_hold_count_max", 0.0),
                float(hold_counts.max()),
            )

    def pop_gate_metrics(self) -> dict:
        """
        Return averaged gate diagnostics and reset the accumulator.

        Returns:
            dict[str, float]:
                Tensorboard-friendly scalar metrics. All keys are prefixed
                with ``gate/`` so that they form one group in the logs.
        """
        decisions = float(self._gate_stats.get("decisions", 0.0))

        tau_values = float(self._gate_stats.get("tau_finite", 0.0))
        tau_mean = (
            float(self._gate_stats.get("tau_sum", 0.0)) / tau_values
            if tau_values > 0.0
            else 0.0
        )

        metrics = {
            # Read-only maturity diagnostics. "stage" is no longer a
            # training stage: 0 = window cold start, 1 = p_t annealing,
            # 2 = steady state at p_min.
            "gate/stage": float(self.q_gate_stage),
            "gate/ready": float(bool(self.q_gate_ready)),
            # Legacy key names consumed by the runner log line:
            # "hold_budget" now reports the target query ratio p_t and
            # "tau_hold" reports the quantile threshold tau_t.
            "gate/hold_budget": float(self.q_query_ratio),
            "gate/tau_hold": float(tau_mean),
            "gate/p_target": float(self.q_query_ratio),
            "gate/tau": float(tau_mean),
            "gate/window_fill": (
                float(self._gate_score_count)
                / float(max(1, self.q_gate_window_size))
            ),
            "gate/audit_prob": float(self.q_audit_prob),
        }

        if decisions <= 0.0:
            self._gate_stats_reset()
            return metrics

        queries = float(self._gate_stats.get("queries", 0.0))
        holds = float(self._gate_stats.get("holds", 0.0))
        audits = float(self._gate_stats.get("audits", 0.0))
        candidates = float(
            self._gate_stats.get("candidate_holds", 0.0)
        )

        score_sum = float(self._gate_stats.get("score_sum", 0.0))
        score_sq_sum = float(
            self._gate_stats.get("score_sq_sum", 0.0)
        )
        score_mean = score_sum / decisions
        score_var = max(
            0.0, score_sq_sum / decisions - score_mean * score_mean
        )

        query_ratio = queries / decisions
        p_target = float(
            self._gate_stats.get("p_target_sum", 0.0)
        ) / decisions

        metrics.update(
            {
                "gate/query_ratio": query_ratio,
                "gate/hold_ratio": holds / decisions,
                # Deviation between the realised query frequency and the
                # scheduled target ratio p_t.
                "gate/query_ratio_error": query_ratio - p_target,
                # Hold share implied by the threshold alone, before audit.
                "gate/nominal_hold_ratio": candidates / decisions,
                "gate/audit_ratio": audits / decisions,
                "gate/audit_over_candidates": (
                    audits / candidates if candidates > 0.0 else 0.0
                ),
                "gate/query_interval": (
                    decisions / queries if queries > 0.0 else float(decisions)
                ),
                "gate/mean_hold_length": (
                    holds / queries if queries > 0.0 else 0.0
                ),
                "gate/force_first_ratio": (
                    self._gate_stats.get("force_first", 0.0) / decisions
                ),
                "gate/force_kmax_ratio": (
                    self._gate_stats.get("force_kmax", 0.0) / decisions
                ),
                "gate/safety_ratio": (
                    self._gate_stats.get("safety", 0.0) / decisions
                ),
                "gate/support_ratio": (
                    self._gate_stats.get("support", 0.0) / decisions
                ),
                "gate/ood_ratio": (
                    self._gate_stats.get("ood", 0.0) / decisions
                ),
                "gate/window_cold_ratio": (
                    self._gate_stats.get("window_cold", 0.0) / decisions
                ),
                "gate/score_mean": score_mean,
                "gate/score_std": float(np.sqrt(score_var)),
                "gate/score_min": float(self._gate_score_min),
                "gate/score_max": float(self._gate_score_max),
                "gate/criticality_mean": (
                    self._gate_stats.get("criticality_sum", 0.0)
                    / decisions
                ),
                "gate/criticality_std": (
                    self._gate_stats.get("criticality_std_sum", 0.0)
                    / decisions
                ),
                "gate/query_value_mean": (
                    self._gate_stats.get("query_value_sum", 0.0)
                    / decisions
                ),
                "gate/hold_value_mean": (
                    self._gate_stats.get("hold_value_sum", 0.0)
                    / decisions
                ),
                "gate/hold_count_mean": (
                    self._gate_stats.get("hold_count_sum", 0.0)
                    / decisions
                ),
                "gate/hold_count_max": float(
                    getattr(self, "_gate_hold_count_max", 0.0)
                ),
                "gate/action_age_mean": (
                    self._gate_stats.get("action_age_sum", 0.0)
                    / decisions
                ),
            }
        )

        self._gate_stats_reset()

        return metrics

    def get_actor_action_probs(self, obs, rnn_states_actor, masks):
        if not hasattr(self.actor, "get_action_probs"):
            raise AttributeError(
                "PPOActor must implement get_action_probs() so that Q_query = sum_a pi(a|h) Q(x,a) can be computed."
            )

        result = self.actor.get_action_probs(obs, rnn_states_actor, masks)

        if isinstance(result, tuple):
            action_probs = result[0]
        else:
            action_probs = result

        action_probs = check(action_probs).to(**self.tpdv)

        if action_probs.shape[-1] != self.action_dim:
            raise ValueError(
                f"Expected {self.action_dim} action probabilities, received shape {tuple(action_probs.shape)}."
            )
        return action_probs

    @torch.no_grad()
    def compute_q_criticality(
        self,
        obs,
        actor_rnn_states=None,
        masks=None,
        action_probs=None,
    ):
        """
        Estimate query advantage with the frozen target Q ensemble.

        For each target-Q ensemble member k:

            C_k(x) = sum_a pi(a|h) * Q_k(x, a) - Q_k(x, previous_action)

        Returns:
            dict with keys criticality_mean, criticality_std, gate_score,
            query_value_mean, hold_value_mean (all shape [N]).
        """
        batch_size = int(obs.shape[0])
        if batch_size != self.rollout_num:
            raise ValueError(
                "Online Q gate expects batch size equal to n_rollout_threads."
            )

        context = self.execution_context

        previous_actions = np.zeros(batch_size, dtype=np.int64)
        if context.last_actions is not None:
            previous_actions = (
                context.last_actions.detach()
                .cpu()
                .numpy()
                .reshape(-1)
                .astype(np.int64)
            )
        previous_actions = np.where(
            context.has_last_action, previous_actions, 0
        )

        remaining_times = 1.0 - context.episode_steps.astype(np.float32) / self.episode_limit

        q_inputs = self.build_q_inputs(
            obs=obs,
            previous_actions=previous_actions,
            hold_counts=context.hold_counts,
            remaining_times=remaining_times,
            has_previous_action=context.has_last_action,
        )

        if action_probs is None:
            if actor_rnn_states is None or masks is None:
                raise ValueError(
                    "actor_rnn_states and masks are required when action_probs is None."
                )
            action_probs = self.get_actor_action_probs(
                check(obs).to(**self.tpdv),
                actor_rnn_states,
                masks,
            )
        else:
            action_probs = check(action_probs).to(**self.tpdv)

        if action_probs.shape != (batch_size, self.action_dim):
            raise ValueError(
                f"action_probs must have shape [{batch_size}, {self.action_dim}], "
                f"got {tuple(action_probs.shape)}."
            )

        previous_actions_tensor = torch.as_tensor(
            previous_actions, dtype=torch.long, device=self.device
        )

        head_criticalities = []
        head_query_values = []
        head_hold_values = []
        head_q_values = []

        for head_id, target_q in enumerate(self.q_target_ensemble):
            q_values, next_hidden = target_q(
                q_inputs,
                context.q_target_rnn_states[head_id],
            )
            context.q_target_rnn_states[head_id] = next_hidden.detach()

            query_value = torch.sum(action_probs * q_values, dim=-1)
            hold_value = q_values.gather(
                dim=-1, index=previous_actions_tensor.unsqueeze(-1)
            ).squeeze(-1)

            head_query_values.append(query_value)
            head_hold_values.append(hold_value)
            head_criticalities.append(query_value - hold_value)
            head_q_values.append(q_values.float())

        criticalities = torch.stack(head_criticalities, dim=0)
        query_values = torch.stack(head_query_values, dim=0)
        hold_values = torch.stack(head_hold_values, dim=0)

        criticality_mean = criticalities.mean(dim=0)
        criticality_std = criticalities.std(dim=0, unbiased=False)

        return {
            "criticality_mean": criticality_mean,
            "criticality_std": criticality_std,
            "gate_score": criticality_mean + self.q_beta * criticality_std,
            "query_value_mean": query_values.mean(dim=0),
            "hold_value_mean": hold_values.mean(dim=0),
            # Per-head diagnostics (read-only, used by the reliability
            # analysis; they do not affect any decision).
            "criticality_heads": criticalities,                     # [K, N]
            "q_values_heads": torch.stack(head_q_values, dim=0),    # [K, N, A]
        }

    def safety_states_judge(self, obs):
        judgement = np.zeros(obs.shape[0], dtype=np.float32)

        for i in range(obs.shape[0]):
            state = self.states_select_and_recover(obs[i])

            if self.obs_dim == 77:
                missile_warning = round(abs(state[26])) > 0
                outside_combat_area = state[27] > 115000
            elif self.obs_dim == 28:
                missile_warning = round(abs(state[13])) > 0
                outside_combat_area = state[0] > 115000
            else:
                raise NotImplementedError

            if missile_warning or outside_combat_area:
                judgement[i] = 1.0

        return judgement

    @torch.no_grad()
    def _select_actions(
        self,
        obs,
        rnn_states_actor,
        masks,
        deterministic=False,
        training=True,
    ):
        """
        Select actual primitive actions under the PPO--gate composite policy.

        Returns:
            selected_actions (LongTensor [N,1]),
            selected_log_probs (FloatTensor [N,1]),
            next_actor_rnn (unchanged for compatibility),
            actual_query_mask (bool ndarray [N]).
        """
        obs_np = np.asarray(obs)
        n_envs = int(obs_np.shape[0])
        if n_envs != self.rollout_num:
            raise ValueError(
                f"Expected {self.rollout_num} rollout environments, got {n_envs}."
            )

        self.reset_rollout_states(masks)

        obs_tensor = check(obs_np).to(**self.tpdv)
        masks_tensor = check(masks).to(**self.tpdv)
        actor_rnn_tensor = check(rnn_states_actor).to(**self.tpdv)

        sampled_actions, sampled_log_probs, action_probs, next_actor_rnn = (
            self.actor.forward_with_probs(
                obs_tensor, actor_rnn_tensor, masks_tensor, deterministic
            )
        )

        context = self.execution_context

        force_first_action = ~context.has_last_action
        force_kmax_query = (
            context.has_last_action & (context.hold_counts >= self.q_k_max)
        )

        safety_query_mask = self.safety_states_judge(obs_np) > 0.5
        support_query_mask, ood_query_mask = self.get_gate_support_ood_masks(obs_np)

        q_info = {
            "criticality_mean": torch.zeros(n_envs, device=self.device),
            "criticality_std": torch.zeros(n_envs, device=self.device),
            "gate_score": torch.zeros(n_envs, device=self.device),
            "query_value_mean": torch.zeros(n_envs, device=self.device),
            "hold_value_mean": torch.zeros(n_envs, device=self.device),
        }

        if self.use_q_critic:
            q_info = self.compute_q_criticality(
                obs=obs_np, action_probs=action_probs,
            )

        gate_scores = q_info["gate_score"].detach().cpu().numpy()

        # --- Single-stage quantile gate ---
        # Training rollouts advance p_t and the score window; evaluation
        # reuses the frozen threshold so it cannot shift the gate.
        if training:
            self._update_gate_state(gate_scores, n_envs)

        window_cold_mask = np.full(
            n_envs, not self.q_gate_ready, dtype=np.bool_
        )

        forced_query_mask = (
            force_first_action
            | force_kmax_query
            | safety_query_mask
            | support_query_mask
            | ood_query_mask
        )

        gate_query_mask = gate_scores > float(self.q_tau_current)

        nominal_query_mask = forced_query_mask | gate_query_mask

        candidate_hold_mask = ~nominal_query_mask

        if (
            training
            and self.q_audit_prob > 0.0
            and candidate_hold_mask.any()
        ):
            audit_query_mask = (
                candidate_hold_mask
                & (np.random.random(n_envs) < self.q_audit_prob)
            )
        else:
            audit_query_mask = np.zeros(n_envs, dtype=np.bool_)

        actual_query_mask = nominal_query_mask | audit_query_mask

        query_tensor = torch.as_tensor(
            actual_query_mask, dtype=torch.bool, device=self.device
        )

        previous_actions = torch.zeros_like(sampled_actions)
        if context.last_actions is not None:
            previous_actions.copy_(context.last_actions)

        selected_actions = previous_actions.clone()
        selected_actions[query_tensor] = sampled_actions[query_tensor]

        selected_log_probs = torch.zeros_like(sampled_log_probs)
        selected_log_probs[query_tensor] = sampled_log_probs[query_tensor]

        # Per-head Q values of the *executed* action, gathered from the same
        # forward pass that produced the gate decision. Only diagnostics: the
        # decision path above never reads these tensors.
        q_values_heads = q_info.get("q_values_heads")
        if q_values_heads is not None:
            gather_index = selected_actions.view(1, -1, 1).expand(
                q_values_heads.shape[0], -1, -1
            )
            q_action_heads = (
                q_values_heads.gather(-1, gather_index)
                .squeeze(-1)
                .detach()
                .cpu()
                .numpy()
                .T
            )  # [N, K]
        else:
            q_action_heads = None

        criticality_heads = q_info.get("criticality_heads")
        if criticality_heads is not None:
            criticality_heads = (
                criticality_heads.detach().cpu().numpy().T
            )  # [N, K]
        else:
            criticality_heads = None

        previous_action_indices = (
            previous_actions.detach().cpu().numpy().reshape(-1)
        )
        selected_action_indices = (
            selected_actions.detach().cpu().numpy().reshape(-1)
        )

        had_previous_action = context.has_last_action.copy()

        hold_count_before = context.hold_counts.copy()
        action_age_before = context.action_ages.copy()
        episode_steps_before = context.episode_steps.copy()
        remaining_time_before = np.clip(
            1.0 - episode_steps_before.astype(np.float32) / self.episode_limit,
            0.0,
            1.0,
        )

        # Diagnostic action persistence (independent of hold count)
        same_action_mask = (
            had_previous_action
            & (selected_action_indices == previous_action_indices)
        )
        context.action_ages[:] = np.where(
            same_action_mask, context.action_ages + 1, 0
        )

        # Formal hold count (based strictly on actual query/hold status)
        context.hold_counts[:] = np.where(
            actual_query_mask, 0, context.hold_counts + 1
        )

        context.episode_steps += 1
        context.has_last_action[:] = True

        context.last_actions = selected_actions.detach().clone()
        self.action_log_probs = selected_log_probs.detach().clone()

        self.last_gate_info = {
            "query_mask": actual_query_mask.astype(np.float32),
            "actual_query_mask": actual_query_mask.astype(np.float32),
            "nominal_query_mask": nominal_query_mask.astype(np.float32),
            "gate_query_mask": gate_query_mask.astype(np.float32),
            "candidate_hold_mask": candidate_hold_mask.astype(np.float32),
            "audit_mask": audit_query_mask.astype(np.float32),
            "force_first_action_mask": force_first_action.astype(np.float32),
            "force_kmax_mask": force_kmax_query.astype(np.float32),
            "safety_query_mask": safety_query_mask.astype(np.float32),
            "support_query_mask": support_query_mask.astype(np.float32),
            "ood_query_mask": ood_query_mask.astype(np.float32),
            "window_cold_mask": window_cold_mask.astype(np.float32),
            "rule_query_mask": np.zeros(n_envs, dtype=np.float32),
            "previous_actions": previous_action_indices.copy(),
            "hold_counts": hold_count_before.copy(),
            "query_ages": hold_count_before.copy(),
            "action_ages": action_age_before.copy(),
            "episode_steps": episode_steps_before.copy(),
            "remaining_times": remaining_time_before.copy(),
            "criticality_mean": q_info["criticality_mean"].detach().cpu().numpy(),
            "criticality_std": q_info["criticality_std"].detach().cpu().numpy(),
            "gate_score": gate_scores.copy(),
            "query_value_mean": q_info["query_value_mean"].detach().cpu().numpy(),
            "hold_value_mean": q_info["hold_value_mean"].detach().cpu().numpy(),
            # Per-head diagnostics of the executed action (see above).
            "q_action_heads": (
                q_action_heads.astype(np.float32)
                if q_action_heads is not None
                else np.zeros((n_envs, 0), dtype=np.float32)
            ),
            "criticality_heads": (
                criticality_heads.astype(np.float32)
                if criticality_heads is not None
                else np.zeros((n_envs, 0), dtype=np.float32)
            ),
        }

        # Only training rollouts feed the reported gate statistics.
        if training:
            self._accumulate_gate_metrics(n_envs)

        return (
            selected_actions,
            selected_log_probs,
            next_actor_rnn,
            actual_query_mask,
        )

    @torch.no_grad()
    def get_q_action_probs(
        self,
        obs,
        rnn_states_actor,
        masks,
    ) -> torch.Tensor:
        """
        Evaluate current PPO action probabilities for Q TD targets.

        Args:
            obs:
                np.ndarray or torch.Tensor, shape [B, obs_dim].

            rnn_states_actor:
                np.ndarray or torch.Tensor, shape compatible with the PPO
                actor recurrent-state convention.

            masks:
                np.ndarray or torch.Tensor, shape [B, 1].

        Returns:
            torch.FloatTensor:
                Shape [B, action_dim]. Each row is the current PPO action
                distribution pi_theta(a | h).

        Notes:
            - Uses the current online PPO actor.
            - Does not allow gradients into PPO.
            - Does not mutate PPOPolicy's rollout RNN state.
        """
        actor_was_training = self.actor.training

        # Disable dropout and other stochastic training-time layers while
        # constructing a Q TD target.
        self.actor.eval()

        try:
            action_probs = self.actor.get_action_probs(
                obs,
                rnn_states_actor,
                masks,
            )
        finally:
            self.actor.train(actor_was_training)

        action_probs = check(action_probs).to(**self.tpdv)

        expected_batch = int(np.asarray(obs).shape[0])

        if action_probs.dim() != 2:
            raise ValueError(
                "PPO actor action probabilities must have shape "
                f"[B, action_dim], got {tuple(action_probs.shape)}."
            )

        if action_probs.shape[0] != expected_batch:
            raise ValueError(
                f"Expected action probability batch {expected_batch}, "
                f"got {action_probs.shape[0]}."
            )

        if action_probs.shape[-1] != self.action_dim:
            raise ValueError(
                f"Expected {self.action_dim} action probabilities, "
                f"got {action_probs.shape[-1]}."
            )

        # Protect the TD target from small numerical probability errors.
        action_probs = action_probs.clamp_min(0.0)
        probability_sum = action_probs.sum(
            dim=-1,
            keepdim=True,
        )

        if torch.any(probability_sum <= 0.0):
            raise ValueError(
                "PPO actor returned an invalid zero-mass action distribution."
            )

        return action_probs / probability_sum

    def get_actions(self, obs, rnn_states_actor, rnn_states_critic, masks):
        """
        Returns:
            values,
            actions,
            action_log_probs,
            rnn_states_actor,
            rnn_states_critic,
            query_mask
        """

        with torch.no_grad():
            actions, action_log_probs, rnn_states_actor, query_mask = self._select_actions(
                obs=obs,
                rnn_states_actor=rnn_states_actor,
                masks=masks,
                deterministic=False,
                training=True,
            )

            obs_tensor = check(obs).to(**self.tpdv)
            critic_rnn_tensor = check(rnn_states_critic).to(**self.tpdv)
            masks_tensor = check(masks).to(**self.tpdv)

            values, rnn_states_critic = self.critic(
                obs_tensor,
                critic_rnn_tensor,
                masks_tensor,
            )

        query_mask_tensor = torch.as_tensor(query_mask.reshape(-1, 1), dtype=torch.float32)

        return (
            values,
            actions,
            action_log_probs,
            check(rnn_states_actor).to(**self.tpdv),
            check(rnn_states_critic).to(**self.tpdv),
            query_mask_tensor,
        )

    def get_values(self, obs, rnn_states_critic, masks):
        """
        Returns:
            values
        """
        values, _ = self.critic(obs, rnn_states_critic, masks)
        return values

    def evaluate_actions(self, obs, rnn_states_actor, rnn_states_critic, action, masks, active_masks=None):
        """
        Returns:
            values, action_log_probs, dist_entropy
        """
        action_log_probs, dist_entropy = self.actor.evaluate_actions(obs, rnn_states_actor, action, masks, active_masks)
        values, _ = self.critic(obs, rnn_states_critic, masks)
        return values, action_log_probs, dist_entropy

    def act(self, obs, rnn_states_actor, masks, deterministic=False):
        """
        Returns:
            actions, rnn_states_actor
            deterministic = True
        """
        with torch.no_grad():
            actions, _, rnn_states_actor, _ = self._select_actions(
                obs=obs,
                rnn_states_actor=rnn_states_actor,
                masks=masks,
                deterministic=deterministic,
                training=False,
            )

        return actions, check(rnn_states_actor).to(**self.tpdv)

    def prep_training(self):
        """
        Put trainable modules into training mode.

        Returns:
            None.
        """
        self.actor.train()
        self.critic.train()
        self.q_ensemble.train()
        self.q_target_ensemble.eval()

    def prep_rollout(self):
        """
        Put policy and target Q ensemble into rollout/evaluation mode.

        Returns:
            None.
        """
        self.actor.eval()
        self.critic.eval()
        self.q_ensemble.eval()
        self.q_target_ensemble.eval()

    @torch.no_grad()
    def soft_update_q_targets(self):
        """
        Polyak-averaged update of the target Q ensemble.

        The recurrent hidden states held by the execution contexts are NOT
        reset here. A Polyak update changes the target parameters by a
        factor of tau only, so the cached hidden state remains a valid
        summary of the recent trajectory; zeroing it at every update would
        instead make the online gate's Q estimate jump discontinuously.
        Hidden states are reset only when an environment episode ends
        (``reset_rollout_states``) or when a context is rebuilt.
        """
        tau = self.q_target_tau

        for online_network, target_network in zip(
            self.q_ensemble, self.q_target_ensemble
        ):
            for online_par, target_par in zip(
                online_network.parameters(), target_network.parameters()
            ):
                target_par.data.mul_(1.0 - tau)
                target_par.data.add_(tau * online_par.data)


    def copy(self):
        return PPOPolicy(
            args=self.args,
            obs_space=self.obs_space,
            act_space=self.act_space,
            global_state_space=None,
            device=self.device,
        )

    def all_crucial_states_judge(self, obs, deterministic=False):
        parallel_env_num = obs.shape[0]
        judgement = np.zeros(parallel_env_num, dtype=np.float32)

        for i in range(parallel_env_num):
            state = self.states_select_and_recover(obs[i])
            judgement[i] = self.single_crucial_state_judge(state, i)

        return judgement

    def single_crucial_state_judge(self, curr_state: np.ndarray, i):
        # Check if the length of state sequences are the same
        leaf_num = 0
        if self.obs_dim == 77:
            if curr_state[2] > 100:  # enemy present
                if round(abs(curr_state[26])) > 0:  # warning
                    leaf_num = 1
                elif curr_state[27] > 115 * 1000:  # out of range
                    leaf_num = 99
                elif curr_state[5] < 5500 and (120< curr_state[1] < 150):
                    if curr_state[2] > 5 * 1000:
                        leaf_num = 20
                    else:
                        leaf_num = 21
                else:
                    if round((np.array(curr_state[10:26]).sum())) == 0:  # no missile guiding
                        if abs(curr_state[0]) > 15:  # angle
                            if abs(curr_state[0]) > 120:
                                leaf_num = 2
                            elif abs(curr_state[0]) > 60:
                                leaf_num = 3
                            else:
                                leaf_num = 4
                        else:
                            if curr_state[2] > 140 * 1000:
                                if curr_state[3] < 8 * 1000:
                                    leaf_num = 14
                                elif curr_state[3] > 11.5 * 1000:
                                    leaf_num = 15
                                else:
                                    leaf_num = 16
                            elif curr_state[2] > 125 * 1000:
                                if curr_state[3] < 8 * 1000:
                                    leaf_num = 6
                                elif curr_state[3] > 11.5 * 1000:
                                    leaf_num = 7
                                else:
                                    leaf_num = 8
                            else:
                                if curr_state[3] < 8 * 1000:
                                    leaf_num = 17
                                elif curr_state[3] > 11.5 * 1000:
                                    leaf_num = 18
                                else:
                                    leaf_num = 19
                    else:  # guiding
                        if curr_state[3] > 5 * 1000:
                            leaf_num = 10
                        elif curr_state[3] < 3 * 1000:
                            leaf_num = 11
                        else:
                            if curr_state[2] > 90 * 1000:
                                leaf_num = 12
                            else:
                                leaf_num = 13
            else:
                leaf_num = 0  # enemy die
        elif self.obs_dim == 28:
            if curr_state[6] > 100:  # enemy present
                if round(abs(curr_state[13])) > 0:  # warning
                    leaf_num = 1
                elif curr_state[0] > 115 * 1000:  # out of range
                    leaf_num = 99
                elif curr_state[9] < 5500 and (120< curr_state[8] < 150):
                    if curr_state[1] > 5 * 1000:
                        leaf_num = 20
                    else:
                        leaf_num = 21
                else:
                    if round(curr_state[11]) == 0:  # no missile guiding
                        if abs(curr_state[5]) > 15:  # angle
                            if abs(curr_state[5]) > 120:
                                leaf_num = 2
                            elif abs(curr_state[5]) > 60:
                                leaf_num = 3
                            else:
                                leaf_num = 4
                        else:
                            if curr_state[6] > 140 * 1000:
                                if curr_state[1] < 8 * 1000:
                                    leaf_num = 14
                                elif curr_state[1] > 11.5 * 1000:
                                    leaf_num = 15
                                else:
                                    leaf_num = 16
                            elif curr_state[6] > 125 * 1000:
                                if curr_state[1] < 8 * 1000:
                                    leaf_num = 6
                                elif curr_state[1] > 11.5 * 1000:
                                    leaf_num = 7
                                else:
                                    leaf_num = 8
                            else:
                                if curr_state[1] < 8 * 1000:
                                    leaf_num = 17
                                elif curr_state[1] > 11.5 * 1000:
                                    leaf_num = 18
                                else:
                                    leaf_num = 19
                    else:  # guiding
                        if curr_state[1] > 5 * 1000:
                            leaf_num = 10
                        elif curr_state[1] < 3 * 1000:
                            leaf_num = 11
                        else:
                            if curr_state[6] > 90 * 1000:
                                leaf_num = 12
                            else:
                                leaf_num = 13
            else:
                leaf_num = 0  # enemy die
            # if curr_state[6] > 100:
            #     if round(abs(curr_state[13])) > 0:  # warning
            #         leaf_num = 1
            #     elif curr_state[0] > 115 * 1000:  # out of range
            #         leaf_num = 99
            #     elif curr_state[9] < 5500 and (140 < curr_state[8]) and curr_state[6] < 90 * 1000:
            #         if curr_state[2] > 5.5 * 1000:
            #             leaf_num = 20
            #         else:
            #             leaf_num = 21
            #     else:
            #         if round((curr_state[11])) == 0:  # no missile guiding
            #             if abs(curr_state[5]) > 15:  # angle
            #                 if abs(curr_state[5]) > 120:
            #                     leaf_num = 2
            #                 elif abs(curr_state[5]) > 60:
            #                     leaf_num = 3
            #                 else:
            #                     leaf_num = 4
            #             else:
            #                 if curr_state[6] > 140 * 1000:
            #                     if curr_state[1] < 8 * 1000:
            #                         leaf_num = 14
            #                     elif curr_state[1] > 11.5 * 1000:
            #                         leaf_num = 15
            #                     else:
            #                         leaf_num = 16
            #                 elif curr_state[6] > 125 * 1000:
            #                     if curr_state[1] < 8 * 1000:
            #                         leaf_num = 6
            #                     elif curr_state[1] > 11.5 * 1000:
            #                         leaf_num = 7
            #                     else:
            #                         leaf_num = 8
            #                 else:
            #                     if curr_state[1] < 8 * 1000:
            #                         leaf_num = 17
            #                     elif curr_state[1] > 11.5 * 1000:
            #                         leaf_num = 18
            #                     else:
            #                         leaf_num = 19
            #         else:  # guiding
            #             if 140 > curr_state[8] or round(curr_state[12]) == 1:
            #                 if curr_state[1] < 8 * 1000:
            #                     leaf_num = 30
            #                 elif curr_state[1] > 11.5 * 1000:
            #                     leaf_num = 31
            #                 else:
            #                     leaf_num = 32
            #             else:
            #                 if curr_state[1] > 5 * 1000:
            #                     leaf_num = 10
            #                 elif curr_state[1] < 3 * 1000:
            #                     leaf_num = 11
            #                 else:
            #                     if curr_state[6] > 90 * 1000:
            #                         leaf_num = 12
            #                     else:
            #                         leaf_num = 13
            # else:
            #     leaf_num = 0  # enemy die
        else:
            raise NotImplementedError

        # Precompute state divisions indices
        if leaf_num != self.leaf_num[i]:
            self.leaf_num[i] = leaf_num  # leaf num update
            return 1
        else:
            return 0

    def states_select_and_recover(self, state:np.ndarray):
        new_state = state[self.state_select_index]
        recover_state = new_state * self.state_recover_scale
        return recover_state

    def get_gate_support_ood_masks(self, obs):
        """
        Return forced-query masks for support and OOD checks.

        Args:
            obs:
                np.ndarray, shape [N, obs_dim].

        Returns:
            tuple[np.ndarray, np.ndarray]:
                support_query_mask: bool array [N].
                    True means insufficient support and force query.

                ood_query_mask: bool array [N].
                    True means OOD and force query.

        Notes:
            The default implementation disables these constraints. A concrete
            support/OOD estimator may override this method later, but it must
            use deployment-available local information only.
        """
        n_envs = int(obs.shape[0])

        support_query_mask = np.zeros(n_envs, dtype=np.bool_)
        ood_query_mask = np.zeros(n_envs, dtype=np.bool_)

        return support_query_mask, ood_query_mask

    def target_gate_query_mask(
        self,
        obs,
        previous_actions,
        hold_counts,
        gate_scores,
        has_previous_action,
    ) -> np.ndarray:
        """
        Evaluate nominal query/hold decisions for Q TD targets.

        Args:
            obs:
                np.ndarray, shape [B, obs_dim].

            previous_actions:
                np.ndarray[int64], shape [B].
                At x_{t+1}, this must equal the executed action a_t.

            hold_counts:
                np.ndarray, shape [B].
                Number of held primitive steps already executed since the
                most recent actual PPO query.

            gate_scores:
                np.ndarray, shape [B].
                score = criticality_mean + beta * criticality_std.

            has_previous_action:
                np.ndarray[bool], shape [B].

        Returns:
            np.ndarray[bool], shape [B].
                True means nominal PPO query.
                False means nominal action hold.

        Notes:
            This function is deterministic and side-effect free. It applies
            the same quantile threshold as the online gate but never the
            audit override (audit is a behaviour-policy coverage mechanism,
            not part of the TD target policy).
        """
        obs = np.asarray(obs)
        previous_actions = np.asarray(
            previous_actions,
            dtype=np.int64,
        ).reshape(-1)
        hold_counts = np.asarray(
            hold_counts,
            dtype=np.float32,
        ).reshape(-1)
        gate_scores = np.asarray(
            gate_scores,
            dtype=np.float32,
        ).reshape(-1)
        has_previous_action = np.asarray(
            has_previous_action,
            dtype=np.bool_,
        ).reshape(-1)

        if obs.ndim != 2:
            raise ValueError(
                f"obs must have shape [B, obs_dim], got {obs.shape}."
            )

        batch_size = obs.shape[0]

        for name, value in (
            ("previous_actions", previous_actions),
            ("hold_counts", hold_counts),
            ("gate_scores", gate_scores),
            ("has_previous_action", has_previous_action),
        ):
            if value.shape[0] != batch_size:
                raise ValueError(
                    f"{name} must have batch size {batch_size}, "
                    f"got {value.shape[0]}."
                )

        if np.any(previous_actions < 0) or np.any(
            previous_actions >= self.action_dim
        ):
            raise ValueError(
                "previous_actions contains an invalid discrete action index."
            )

        # Cold start: the online gate performs full query until the score
        # window is filled, so the TD target follows the same rule.
        if not self.q_gate_ready:
            return np.ones(batch_size, dtype=np.bool_)

        force_first_query = ~has_previous_action

        force_kmax_query = (
            has_previous_action
            & (hold_counts >= self.q_k_max)
        )

        safety_query_mask = (
            self.safety_states_judge(obs) > 0.5
        )

        if hasattr(self, "get_gate_support_ood_masks"):
            support_query_mask, ood_query_mask = (
                self.get_gate_support_ood_masks(obs)
            )

            support_query_mask = np.asarray(
                support_query_mask,
                dtype=np.bool_,
            ).reshape(-1)

            ood_query_mask = np.asarray(
                ood_query_mask,
                dtype=np.bool_,
            ).reshape(-1)
        else:
            # No support/OOD estimator is enabled in the first version.
            support_query_mask = np.zeros(
                batch_size,
                dtype=np.bool_,
            )
            ood_query_mask = np.zeros(
                batch_size,
                dtype=np.bool_,
            )

        score_query_mask = (
            gate_scores > float(self.q_tau_current)
        )

        return (
            force_first_query
            | force_kmax_query
            | safety_query_mask
            | support_query_mask
            | ood_query_mask
            | score_query_mask
        )

class Critic(nn.Module):  # According to (s,a), directly calculate Q(s,a)
    def __init__(self, state_dim, action_dim, hidden_width):
        super(Critic, self).__init__()
        # Q1
        self.l1 = nn.Linear(state_dim + action_dim, hidden_width)
        self.l2 = nn.Linear(hidden_width, hidden_width)
        self.l3 = nn.Linear(hidden_width, 1)
        # Q2
        self.l4 = nn.Linear(state_dim + action_dim, hidden_width)
        self.l5 = nn.Linear(hidden_width, hidden_width)
        self.l6 = nn.Linear(hidden_width, 1)

    def forward(self, critic_input):
        # s_a = torch.cat([s, a], 1)
        q1 = F.relu(self.l1(critic_input))
        q1 = F.relu(self.l2(q1))
        q1 = self.l3(q1)

        q2 = F.relu(self.l4(critic_input))
        q2 = F.relu(self.l5(q2))
        q2 = self.l6(q2)

        return q1, q2



class ExecutionContext:
    """
    Per-environment execution state for composite policy (PPO + gate).

    This object holds the history-dependent information that is required
    for query/hold decisions and Q criticality estimation.
    """
    def __init__(
        self,
        rollout_num: int,
        q_num_heads: int,
        q_hidden_dim: int,
        device: torch.device,
    ):
        self.last_actions = None                          # torch.LongTensor [rollout_num]
        self.has_last_action = np.zeros(rollout_num, dtype=np.bool_)
        self.hold_counts = np.zeros(rollout_num, dtype=np.int64)
        self.action_ages = np.zeros(rollout_num, dtype=np.int64)
        self.episode_steps = np.zeros(rollout_num, dtype=np.int64)

        # Recurrent hidden states for the target Q ensemble (one per head)
        self.q_target_rnn_states = [
            torch.zeros(
                1,
                rollout_num,
                q_hidden_dim,
                dtype=torch.float32,
                device=device,
            )
            for _ in range(q_num_heads)
        ]


class RecurrentDiscreteQ(nn.Module):
    """
    Recurrent discrete-action policy-evaluation Q network.

    The PPO actor is feed-forward, but the Q estimator remains recurrent so
    that it can encode primitive-step observation/action history in the POMDP.

    Inputs
    ------
    q_inputs:
        Step mode:
            torch.Tensor [B, input_dim]

        Sequence mode:
            torch.Tensor [B, L, input_dim]

    hidden:
        Optional torch.Tensor [1, B, hidden_dim].

        If None, PyTorch GRU initializes the hidden state to zero.

    Outputs
    -------
    q_values:
        Step mode:
            torch.Tensor [B, action_dim]

        Sequence mode:
            torch.Tensor [B, L, action_dim]

    next_hidden:
        torch.Tensor [1, B, hidden_dim].

    Notes
    -----
    Each network outputs Q values for all discrete actions in one forward
    pass. Different instances form the online/target Q ensembles.
    """

    def __init__(
        self,
        input_dim: int,
        action_dim: int,
        hidden_dim: int = 128,
        feature_dim: int = 128,
    ):
        """
        Args:
            input_dim:
                Final Q input feature dimension.

            action_dim:
                Number of discrete primitive actions.

            hidden_dim:
                GRU hidden-state dimension.

            feature_dim:
                Input encoder output dimension.

        Returns:
            None.
        """
        super().__init__()

        self.input_dim = int(input_dim)
        self.action_dim = int(action_dim)
        self.hidden_dim = int(hidden_dim)
        self.feature_dim = int(feature_dim)
        self.num_recurrent_layers = 1

        if self.input_dim <= 0:
            raise ValueError(
                f"input_dim must be positive, got {self.input_dim}."
            )

        if self.action_dim <= 0:
            raise ValueError(
                f"action_dim must be positive, got {self.action_dim}."
            )

        if self.hidden_dim <= 0:
            raise ValueError(
                f"hidden_dim must be positive, got {self.hidden_dim}."
            )

        if self.feature_dim <= 0:
            raise ValueError(
                f"feature_dim must be positive, got {self.feature_dim}."
            )

        self.input_encoder = nn.Sequential(
            nn.Linear(self.input_dim, self.feature_dim),
            nn.LayerNorm(self.feature_dim),
            nn.ReLU(),
        )

        self.gru = nn.GRU(
            input_size=self.feature_dim,
            hidden_size=self.hidden_dim,
            num_layers=self.num_recurrent_layers,
            batch_first=True,
        )

        self.q_head = nn.Sequential(
            nn.Linear(self.hidden_dim, self.hidden_dim),
            nn.ReLU(),
            nn.Linear(self.hidden_dim, self.action_dim),
        )

    def initial_hidden(
        self,
        batch_size: int,
        device: torch.device,
    ) -> torch.Tensor:
        """
        Create a zero GRU hidden state.

        Args:
            batch_size:
                Number of independent sequences B.

            device:
                Target torch device.

        Returns:
            torch.FloatTensor:
                Shape [1, B, hidden_dim].
        """
        batch_size = int(batch_size)

        if batch_size <= 0:
            raise ValueError(
                f"batch_size must be positive, got {batch_size}."
            )

        return torch.zeros(
            self.num_recurrent_layers,
            batch_size,
            self.hidden_dim,
            dtype=torch.float32,
            device=device,
        )

    def _validate_hidden(
        self,
        hidden,
        batch_size: int,
        device: torch.device,
        dtype: torch.dtype,
    ):
        """
        Validate and normalize an optional GRU hidden state.

        Args:
            hidden:
                None or tensor [1, B, hidden_dim].

            batch_size:
                Expected sequence batch size B.

            device:
                Q input device.

            dtype:
                Q input dtype.

        Returns:
            None or torch.Tensor [1, B, hidden_dim].
        """
        if hidden is None:
            return None

        if not torch.is_tensor(hidden):
            hidden = torch.as_tensor(
                hidden,
                dtype=dtype,
                device=device,
            )
        else:
            hidden = hidden.to(
                device=device,
                dtype=dtype,
            )

        expected_shape = (
            self.num_recurrent_layers,
            batch_size,
            self.hidden_dim,
        )

        if tuple(hidden.shape) != expected_shape:
            raise ValueError(
                "Invalid recurrent Q hidden-state shape: "
                f"expected {expected_shape}, got {tuple(hidden.shape)}."
            )

        return hidden.contiguous()

    def forward(
        self,
        q_inputs: torch.Tensor,
        hidden: torch.Tensor = None,
    ):
        """
        Evaluate all discrete-action Q values.

        Args:
            q_inputs:
                Step mode:
                    [B, input_dim]

                Sequence mode:
                    [B, L, input_dim]

            hidden:
                Optional GRU hidden state [1, B, hidden_dim].

        Returns:
            tuple:
                q_values:
                    Step mode: [B, action_dim]
                    Sequence mode: [B, L, action_dim]

                next_hidden:
                    [1, B, hidden_dim]
        """
        if not torch.is_tensor(q_inputs):
            raise TypeError(
                "q_inputs must be a torch.Tensor."
            )

        if q_inputs.dim() not in (2, 3):
            raise ValueError(
                "q_inputs must have shape [B, input_dim] or "
                f"[B, L, input_dim], got {tuple(q_inputs.shape)}."
            )

        if q_inputs.shape[-1] != self.input_dim:
            raise ValueError(
                f"Expected Q input dimension {self.input_dim}, "
                f"got {q_inputs.shape[-1]}."
            )

        if not torch.is_floating_point(q_inputs):
            q_inputs = q_inputs.float()

        if not torch.isfinite(q_inputs).all():
            raise ValueError(
                "q_inputs contains NaN or infinite values."
            )

        step_mode = q_inputs.dim() == 2

        if step_mode:
            q_inputs = q_inputs.unsqueeze(1)

        batch_size = int(q_inputs.shape[0])

        hidden = self._validate_hidden(
            hidden=hidden,
            batch_size=batch_size,
            device=q_inputs.device,
            dtype=q_inputs.dtype,
        )

        encoded_features = self.input_encoder(q_inputs)

        recurrent_features, next_hidden = self.gru(
            encoded_features,
            hidden,
        )

        q_values = self.q_head(recurrent_features)

        if step_mode:
            q_values = q_values.squeeze(1)

        return q_values, next_hidden


class GateCompatiblePPOActor(nn.Module):
    """
    Feed-forward discrete PPO actor used by PPOPolicy and the Q gate.

    The current implementation intentionally does not support:

        use_recurrent_policy=True
        use_prior=True

    Public interfaces remain compatible with the existing PPO framework:

        forward(...)
            -> actions, action_log_probs, rnn_states

        forward_with_probs(...)
            -> actions, action_log_probs, action_probs, rnn_states

        get_action_probs(...)
            -> action_probs

        evaluate_actions(...)
            -> action_log_probs, dist_entropy

    Although rnn_states and masks remain in the function signatures, they are
    compatibility arguments only and are not used by the feed-forward actor.

    Distribution invariant
    ----------------------
    Action sampling, sampled-action log-probabilities, full action
    probabilities, PPO evaluation log-probabilities, and entropy all come
    from the same torch.distributions.Categorical distribution.

    This ensures that the Q-gate query value

        V_query(x) = sum_a pi(a | o) Q(x, a)

    uses exactly the same PPO distribution as environment action sampling.
    """

    def __init__(
        self,
        args,
        obs_space,
        act_space,
        device: torch.device = torch.device("cpu"),
    ):
        """
        Args:
            args:
                PPO configuration object.

            obs_space:
                Gym-like observation space with shape [obs_dim].

            act_space:
                Gym-like discrete action space with attribute n.

            device:
                Device used for network parameters and actor tensors.

        Returns:
            None.
        """
        super().__init__()

        if not hasattr(act_space, "n"):
            raise NotImplementedError(
                "GateCompatiblePPOActor requires a discrete action space."
            )

        if bool(getattr(args, "use_prior", False)):
            raise NotImplementedError(
                "The current VJRL PPO actor does not support use_prior=True. "
                "Set use_prior=False."
            )

        if bool(getattr(args, "use_recurrent_policy", False)):
            raise NotImplementedError(
                "The current VJRL PPO actor is feed-forward and does not "
                "support use_recurrent_policy=True. "
                "Set use_recurrent_policy=False."
            )

        self.gain = args.gain
        self.hidden_size = args.hidden_size
        self.act_hidden_size = args.act_hidden_size
        self.activation_id = args.activation_id

        self.use_feature_normalization = (
            args.use_feature_normalization
        )
        self.use_orthogonal_init = args.use_orthogonal_init

        # Explicitly fixed by the current method implementation.
        self.use_recurrent_policy = False
        self.use_prior = False

        # These fields are retained only for configuration compatibility.
        # Dropout is not claimed as active unless the actual MLPBase/ACTLayer
        # implementations contain Dropout modules.
        self.use_dropout = bool(
            getattr(args, "use_dropout", False)
        )
        self.dropout_ratio = float(
            getattr(args, "dropout_ratio", 0.0)
        )

        self.obs_dim = int(obs_space.shape[0])
        self.action_dim = int(act_space.n)

        if self.obs_dim <= 0:
            raise ValueError(
                f"obs_dim must be positive, got {self.obs_dim}."
            )

        if self.action_dim <= 0:
            raise ValueError(
                f"action_dim must be positive, got {self.action_dim}."
            )

        self.device = device
        self.tpdv = {
            "dtype": torch.float32,
            "device": device,
        }

        # Feed-forward observation encoder.
        self.base = MLPBase(
            obs_space,
            self.hidden_size,
            self.activation_id,
            self.use_feature_normalization,
            self.use_orthogonal_init,
        )

        actor_feature_dim = int(self.base.output_size)

        # Existing repository action head.
        self.act = ACTLayer(
            act_space,
            actor_feature_dim,
            self.act_hidden_size,
            self.activation_id,
            self.gain,
            self.use_orthogonal_init,
        )

        self.to(device)

    def _prepare_obs(self, obs) -> torch.Tensor:
        """
        Convert and validate actor observations.

        Args:
            obs:
                np.ndarray or torch.Tensor [B, obs_dim].

        Returns:
            torch.FloatTensor:
                Shape [B, obs_dim].
        """
        obs_tensor = check(obs).to(**self.tpdv)

        if obs_tensor.dim() != 2:
            raise ValueError(
                "GateCompatiblePPOActor expects observations with shape "
                f"[B, obs_dim], got {tuple(obs_tensor.shape)}."
            )

        if obs_tensor.shape[-1] != self.obs_dim:
            raise ValueError(
                f"Expected observation dimension {self.obs_dim}, "
                f"got {obs_tensor.shape[-1]}."
            )

        if not torch.isfinite(obs_tensor).all():
            raise ValueError(
                "Actor observation contains NaN or infinite values."
            )

        return obs_tensor

    def _prepare_compatibility_rnn_state(
        self,
        rnn_states,
        batch_size: int,
    ):
        """
        Preserve the existing actor return interface without using an RNN.

        Args:
            rnn_states:
                Existing runner-provided recurrent-state placeholder, or None.

            batch_size:
                Actor batch size B.

        Returns:
            torch.FloatTensor or None:
                The input state converted to the actor device. It is returned
                unchanged by actor forward methods.

        Notes:
            No shape-specific recurrent validation is performed because this
            actor does not consume the state.
        """
        if rnn_states is None:
            return None

        if torch.is_tensor(rnn_states):
            return rnn_states.to(**self.tpdv)

        return check(rnn_states).to(**self.tpdv)

    def _encode(self, obs: torch.Tensor) -> torch.Tensor:
        """
        Encode observations with the feed-forward actor backbone.

        Args:
            obs:
                torch.FloatTensor [B, obs_dim].

        Returns:
            torch.FloatTensor:
                Shape [B, actor_feature_dim].
        """
        return self.base(obs)

    def _distribution(
        self,
        actor_features: torch.Tensor,
    ) -> Categorical:
        """
        Construct the actor's categorical action distribution.

        Args:
            actor_features:
                torch.FloatTensor [B, actor_feature_dim].

        Returns:
            torch.distributions.Categorical:
                Batch shape [B], with action probabilities [B, action_dim].
        """
        action_probs = self.act.get_probs(actor_features)

        if not torch.is_tensor(action_probs):
            action_probs = check(action_probs).to(**self.tpdv)

        if action_probs.dim() != 2:
            raise ValueError(
                "ACTLayer.get_probs() must return [B, action_dim], "
                f"got {tuple(action_probs.shape)}."
            )

        if action_probs.shape[-1] != self.action_dim:
            raise ValueError(
                f"Expected {self.action_dim} action probabilities, "
                f"got {action_probs.shape[-1]}."
            )

        if not torch.isfinite(action_probs).all():
            raise ValueError(
                "ACTLayer returned NaN or infinite action probabilities."
            )

        # Protect against small numerical errors while maintaining a valid
        # differentiable categorical distribution.
        action_probs = torch.clamp(
            action_probs,
            min=1e-8,
        )

        action_probs = action_probs / action_probs.sum(
            dim=-1,
            keepdim=True,
        ).clamp_min(1e-8)

        return Categorical(probs=action_probs)

    @staticmethod
    def _sample_from_distribution(
        distribution: Categorical,
        deterministic: bool,
    ):
        """
        Sample or greedily select actions.

        Args:
            distribution:
                Categorical distribution with batch shape [B].

            deterministic:
                If True, select the maximum-probability action.

        Returns:
            tuple:
                actions:
                    torch.LongTensor [B, 1].

                action_log_probs:
                    torch.FloatTensor [B, 1].
        """
        if deterministic:
            actions = distribution.probs.argmax(dim=-1)
        else:
            actions = distribution.sample()

        action_log_probs = distribution.log_prob(actions)

        return (
            actions.unsqueeze(-1),
            action_log_probs.unsqueeze(-1),
        )

    def forward(
        self,
        obs,
        rnn_states,
        masks,
        deterministic: bool = False,
    ):
        """
        Sample PPO actions with the feed-forward actor.

        Args:
            obs:
                np.ndarray or torch.Tensor [B, obs_dim].

            rnn_states:
                Compatibility argument. Not used by the actor.

            masks:
                Compatibility argument. Not used by the actor.

            deterministic:
                If True, select the maximum-probability action.

        Returns:
            tuple:
                actions:
                    torch.LongTensor [B, 1].

                action_log_probs:
                    torch.FloatTensor [B, 1].

                next_rnn_states:
                    Input rnn_states returned unchanged for compatibility.
        """
        del masks

        obs_tensor = self._prepare_obs(obs)

        compatibility_rnn_state = (
            self._prepare_compatibility_rnn_state(
                rnn_states,
                batch_size=obs_tensor.shape[0],
            )
        )

        actor_features = self._encode(obs_tensor)
        distribution = self._distribution(actor_features)

        actions, action_log_probs = (
            self._sample_from_distribution(
                distribution,
                deterministic,
            )
        )

        return (
            actions,
            action_log_probs,
            compatibility_rnn_state,
        )

    def forward_with_probs(
        self,
        obs,
        rnn_states,
        masks,
        deterministic: bool = False,
    ):
        """
        Sample PPO actions and return the complete action distribution.

        Args:
            obs:
                np.ndarray or torch.Tensor [B, obs_dim].

            rnn_states:
                Compatibility argument. Not used by the actor.

            masks:
                Compatibility argument. Not used by the actor.

            deterministic:
                If True, select the maximum-probability action.

        Returns:
            tuple:
                actions:
                    torch.LongTensor [B, 1].

                action_log_probs:
                    torch.FloatTensor [B, 1].

                action_probs:
                    torch.FloatTensor [B, action_dim].

                next_rnn_states:
                    Input rnn_states returned unchanged for compatibility.
        """
        del masks

        obs_tensor = self._prepare_obs(obs)

        compatibility_rnn_state = (
            self._prepare_compatibility_rnn_state(
                rnn_states,
                batch_size=obs_tensor.shape[0],
            )
        )

        actor_features = self._encode(obs_tensor)
        distribution = self._distribution(actor_features)

        actions, action_log_probs = (
            self._sample_from_distribution(
                distribution,
                deterministic,
            )
        )

        return (
            actions,
            action_log_probs,
            distribution.probs,
            compatibility_rnn_state,
        )

    def get_action_probs(
        self,
        obs,
        rnn_states=None,
        masks=None,
    ) -> torch.Tensor:
        """
        Return the full current PPO action distribution.

        Args:
            obs:
                np.ndarray or torch.Tensor [B, obs_dim].

            rnn_states:
                Compatibility argument. Ignored.

            masks:
                Compatibility argument. Ignored.

        Returns:
            torch.FloatTensor:
                Shape [B, action_dim].
        """
        del rnn_states
        del masks

        obs_tensor = self._prepare_obs(obs)
        actor_features = self._encode(obs_tensor)
        distribution = self._distribution(actor_features)

        return distribution.probs

    def evaluate_actions(
        self,
        obs,
        rnn_states,
        action,
        masks,
        active_masks=None,
    ):
        """
        Evaluate PPO action log-probabilities and entropy.

        Args:
            obs:
                np.ndarray or torch.Tensor [B, obs_dim].

            rnn_states:
                Compatibility argument. Ignored.

            action:
                Discrete action indices [B] or [B, 1].

            masks:
                Compatibility argument. Ignored.

            active_masks:
                Optional [B] or [B, 1] mask for entropy averaging.

        Returns:
            tuple:
                action_log_probs:
                    torch.FloatTensor [B, 1].

                dist_entropy:
                    If active_masks is None:
                        torch.FloatTensor [B, 1].

                    Otherwise:
                        scalar torch.FloatTensor.
        """
        del rnn_states
        del masks

        obs_tensor = self._prepare_obs(obs)

        action_tensor = torch.as_tensor(
            action,
            dtype=torch.long,
            device=obs_tensor.device,
        )

        if (
            action_tensor.dim() == 2
            and action_tensor.shape[-1] == 1
        ):
            action_tensor = action_tensor.squeeze(-1)

        if action_tensor.dim() != 1:
            raise ValueError(
                "Discrete PPO actions must have shape [B] or [B, 1], "
                f"got {tuple(action_tensor.shape)}."
            )

        if action_tensor.shape[0] != obs_tensor.shape[0]:
            raise ValueError(
                "Action and observation batch sizes differ: "
                f"actions={action_tensor.shape[0]}, "
                f"obs={obs_tensor.shape[0]}."
            )

        if torch.any(action_tensor < 0) or torch.any(
            action_tensor >= self.action_dim
        ):
            raise ValueError(
                "Action tensor contains an invalid discrete action index."
            )

        actor_features = self._encode(obs_tensor)
        distribution = self._distribution(actor_features)

        action_log_probs = distribution.log_prob(
            action_tensor
        ).unsqueeze(-1)

        entropy = distribution.entropy()

        if active_masks is not None:
            active_masks_tensor = check(
                active_masks
            ).to(**self.tpdv)

            if (
                active_masks_tensor.dim() == 2
                and active_masks_tensor.shape[-1] == 1
            ):
                active_masks_tensor = (
                    active_masks_tensor.squeeze(-1)
                )

            if active_masks_tensor.dim() != 1:
                raise ValueError(
                    "active_masks must have shape [B] or [B, 1], "
                    f"got {tuple(active_masks_tensor.shape)}."
                )

            if active_masks_tensor.shape[0] != entropy.shape[0]:
                raise ValueError(
                    "active_masks and entropy batch sizes differ."
                )

            entropy = (
                entropy * active_masks_tensor
            ).sum() / active_masks_tensor.sum().clamp_min(1.0)
        else:
            entropy = entropy.unsqueeze(-1)

        return action_log_probs, entropy

