# -*- coding: utf-8 -*-
"""
VJRL-NPG: the VJRL framework with a Natural Policy Gradient (NPG) actor update.

Identical to VJRL-PPO except for the policy optimizer:
  * composite-policy Q ensemble            (inherited, unchanged)
  * uncertainty-aware query--hold gate     (inherited, unchanged)
  * audit-query mechanism                  (inherited, unchanged)
  * query-restricted policy optimization   (same query-mask filtering; the
                                            actor step is a natural-gradient
                                            step instead of the PPO clip)
  * critic update                          (inherited behaviour: clipped value loss)

The actor update follows the NPG baseline in algorithms/npg:
  1. g = grad_theta E[log pi(a|s) * A]           (advantages normalised over
                                                  the actual query states)
  2. d = F^{-1} g via conjugate gradients, with
        F v = grad_theta ( (grad_theta E[log pi] . v) ) + damping * v
  3. theta <- theta + step_size * d
"""

from typing import Any, Dict, Sequence, Union

import numpy as np
import torch
import torch.nn as nn

from ..vjrl_ppo.ppo_trainer import PPOTrainer as _VJRLPPOTrainer
from ..utils.buffer import ReplayBuffer
from ..utils.utils import check, get_gard_norm


def conjugate_gradient(Ax, b, cg_iters=10, residual_tol=1e-10):
    """Conjugate-gradient solver for A x = b (same as algorithms/npg)."""
    x = torch.zeros_like(b)
    r = b.clone()
    p = r.clone()
    rdotr = torch.dot(r, r)
    for _ in range(cg_iters):
        z = Ax(p)
        v = rdotr / torch.dot(p, z)
        x += v * p
        r -= v * z
        new_rdotr = torch.dot(r, r)
        if new_rdotr < residual_tol:
            break
        mu = new_rdotr / rdotr
        p = r + mu * p
        rdotr = new_rdotr
    return x


class PPOTrainer(_VJRLPPOTrainer):
    """
    VJRL with NPG policy optimization (drop-in replacement for the VJRL-PPO
    trainer: same constructor, same ``train``/``update_ppo`` interface).
    """

    def __init__(self, args, device=torch.device("cpu")):
        super().__init__(args, device)

        # NPG-specific hyperparameters (same names/defaults as algorithms/npg)
        self.cg_iters = int(getattr(args, "cg_iters", 10))
        self.damping = float(getattr(args, "damping", 1e-3))
        self.npg_step_size = float(getattr(args, "npg_step_size", 1e-3))

    # ------------------------------------------------------------------
    # Natural-gradient building blocks
    # ------------------------------------------------------------------
    def fisher_vector_product(
        self,
        policy,
        obs_batch,
        rnn_states_actor_batch,
        actions_batch,
        masks_batch,
        vector,
    ):
        """F @ vector, using the empirical Fisher of the current policy."""
        _, log_probs, _ = policy.evaluate_actions(
            obs_batch,
            rnn_states_actor_batch,
            rnn_states_actor_batch,
            actions_batch,
            masks_batch,
        )
        score = log_probs.mean()
        grads = torch.autograd.grad(
            score, policy.actor.parameters(), create_graph=True
        )
        flat_grads = torch.cat([g.reshape(-1) for g in grads])
        grad_dot_vector = (flat_grads * vector).sum()
        hessian_vector = torch.autograd.grad(
            grad_dot_vector, policy.actor.parameters()
        )
        flat_hessian_vector = torch.cat(
            [g.reshape(-1).detach() for g in hessian_vector]
        )
        return flat_hessian_vector + self.damping * vector

    # ------------------------------------------------------------------
    # Query-restricted minibatch assembly (same rules as VJRL-PPO)
    # ------------------------------------------------------------------
    def _query_restricted_batch(
        self,
        sample: Sequence[Dict[str, Any]],
    ) -> Union[None, Dict[str, torch.Tensor]]:
        if not sample:
            raise ValueError("PPO minibatch sample cannot be empty.")

        if not isinstance(sample[0], dict):
            raise TypeError("PPO sample must contain trajectory dictionaries.")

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
            actions = self._time_array(episode["actions"], "actions")
            transition_count = int(actions.shape[0])

            query_mask = self._time_scalar(
                self._get_episode_field(episode, ["query_mask"]),
                "query_mask",
            )
            if query_mask.shape[0] < transition_count:
                raise ValueError(
                    "query_mask must contain at least one entry per action: "
                    f"actions={transition_count}, "
                    f"query_mask={query_mask.shape[0]}."
                )

            fields = {
                "obs": self._time_array(episode["obs"], "obs")[:transition_count],
                "actions": actions[:transition_count],
                "returns": self._time_array(episode["returns"], "returns")[:transition_count],
                "advantages": self._time_array(episode["advantages"], "advantages")[:transition_count],
                "value_preds": self._time_array(episode["value_preds"], "value_preds")[:transition_count],
                "action_log_probs": self._time_array(
                    episode["action_log_probs"], "action_log_probs"
                )[:transition_count],
                "rnn_states_actor": self._time_array(
                    episode["rnn_states_actor"], "rnn_states_actor"
                )[:transition_count],
                "rnn_states_critic": self._time_array(
                    episode["rnn_states_critic"], "rnn_states_critic"
                )[:transition_count],
                "masks": self._time_array(episode["masks"], "masks")[:transition_count],
            }

            # Only actual query states participate in the policy optimization.
            query_indices = np.flatnonzero(query_mask[:transition_count] > 0.5)
            if query_indices.size == 0:
                continue

            for field_name, field_value in fields.items():
                batch[field_name].append(field_value[query_indices])

        if not batch["obs"]:
            return None

        return {
            name: check(np.concatenate(values, axis=0)).to(**self.tpdv)
            for name, values in batch.items()
        }

    # ------------------------------------------------------------------
    # One minibatch update: natural-gradient actor step + critic update
    # ------------------------------------------------------------------
    def ppo_update(
        self,
        policy,
        sample: Sequence[Dict[str, Any]],
    ) -> Dict[str, Any]:
        data = self._query_restricted_batch(sample)

        if data is None:
            zero = torch.zeros((), dtype=torch.float32, device=self.device)
            return {
                "policy_loss": zero,
                "value_loss": zero,
                "policy_entropy_loss": zero,
                "ratio": torch.ones((), dtype=torch.float32, device=self.device),
                "actor_grad_norm": 0.0,
                "critic_grad_norm": 0.0,
                "updated": False,
            }

        obs_batch = data["obs"]
        actions_batch = data["actions"]
        returns_batch = data["returns"]
        value_preds_batch = data["value_preds"]
        masks_batch = data["masks"]
        actor_rnn_batch = data["rnn_states_actor"]
        critic_rnn_batch = data["rnn_states_critic"]
        advantages_batch = data["advantages"]

        # Normalise advantages over the actual query states (as in VJRL-PPO).
        advantages_batch = (
            advantages_batch - advantages_batch.mean()
        ) / (advantages_batch.std(unbiased=False) + 1e-8)

        values, action_log_probs, dist_entropy = policy.evaluate_actions(
            obs_batch,
            actor_rnn_batch,
            critic_rnn_batch,
            actions_batch,
            masks_batch,
        )

        # ---------------- NPG actor update (query states only) -----------
        policy.optimizer_actor.zero_grad()
        policy_loss = -(action_log_probs * advantages_batch).mean()
        policy_loss.backward(retain_graph=True)

        actor_grads = []
        for param in policy.actor.parameters():
            if param.grad is not None:
                actor_grads.append(param.grad.reshape(-1))
        if not actor_grads:
            raise RuntimeError("No actor gradient was produced by the NPG update.")
        flat_grad = torch.cat(actor_grads).detach()
        policy.optimizer_actor.zero_grad()

        def fisher_vector_product(vector):
            return self.fisher_vector_product(
                policy,
                obs_batch,
                actor_rnn_batch,
                actions_batch,
                masks_batch,
                vector,
            )

        natural_grad = conjugate_gradient(
            fisher_vector_product,
            flat_grad,
            cg_iters=self.cg_iters,
        )
        actor_grad_norm = float(natural_grad.norm().item())

        with torch.no_grad():
            offset = 0
            for param in policy.actor.parameters():
                numel = param.numel()
                param.add_(
                    self.npg_step_size
                    * natural_grad[offset:offset + numel].view_as(param)
                )
                offset += numel

        # ---------------- Critic update (unchanged from VJRL-PPO) --------
        if self.use_clipped_value_loss:
            value_pred_clipped = value_preds_batch + (
                values - value_preds_batch
            ).clamp(-self.clip_param, self.clip_param)
            value_loss = 0.5 * torch.max(
                (values - returns_batch).pow(2),
                (value_pred_clipped - returns_batch).pow(2),
            ).mean()
        else:
            value_loss = 0.5 * (values - returns_batch).pow(2).mean()

        if torch.is_tensor(dist_entropy):
            policy_entropy_loss = -dist_entropy.mean()
        else:
            policy_entropy_loss = torch.as_tensor(
                -dist_entropy, dtype=torch.float32, device=self.device
            )

        critic_loss = self.value_loss_coef * value_loss

        policy.optimizer_critic.zero_grad()
        critic_loss.backward()

        if self.use_max_grad_norm:
            critic_grad_norm = nn.utils.clip_grad_norm_(
                policy.critic.parameters(), self.max_grad_norm
            ).item()
        else:
            critic_grad_norm = get_gard_norm(policy.critic.parameters())

        policy.optimizer_critic.step()

        return {
            "policy_loss": policy_loss.detach(),
            "value_loss": value_loss.detach(),
            "policy_entropy_loss": policy_entropy_loss.detach(),
            "ratio": torch.ones((), dtype=torch.float32, device=self.device),
            "actor_grad_norm": actor_grad_norm,
            "critic_grad_norm": critic_grad_norm,
            "updated": True,
        }


# Alias for callers that prefer an explicit name.
VJRLNPGTrainer = PPOTrainer
