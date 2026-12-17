# -*- coding: utf-8 -*-
"""
Toy-task demo for the VJRL framework (no simulator required).

The real experiments use a proprietary JSBSim-based BVR air-combat simulator.
This script replaces it with a tiny synthetic task that has the same interface
shape (77-dim observation, 10 discrete actions), so that the released code can
be run end-to-end without the simulator.

Task ("target matching"):
    The first 10 entries of the observation contain a one-hot target action
    plus noise. The agent gets reward 1.0 if it picks the target action, else 0.
    Episode length T = 32.

What the script does:
    1. rolls out one episode with the released VJRL policy (gate included);
    2. computes returns and advantages;
    3. runs ONE query-restricted update with VJRL-PPO and ONE with VJRL-NPG;
    4. prints losses / gradient norms / actor parameter movement.

This is a smoke demo, not an experiment: it does not reproduce the paper's
results and does not use the real simulator.

Usage:
    python demo/demo_toy_task.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import torch
import gym.spaces

from config import get_config
from algorithms.vjrl_ppo.ppo_policy import PPOPolicy
from algorithms.vjrl_ppo.ppo_trainer import PPOTrainer as VJRLPPOTrainer
from algorithms.vjrl_npg.ppo_trainer import PPOTrainer as VJRLNPGTrainer

OBS_DIM = 77
NUM_ACTIONS = 10
T = 32


def toy_observation(rng):
    """77-dim observation with a one-hot target in the first 10 entries."""
    obs = np.zeros((1, OBS_DIM), dtype=np.float32)
    obs[0, :NUM_ACTIONS] = 0.25 * rng.normal(size=NUM_ACTIONS)
    obs[0, rng.integers(NUM_ACTIONS)] = 1.0
    return obs


def toy_reward(obs, action):
    target = int(np.argmax(obs[0, :NUM_ACTIONS]))
    return 1.0 if int(action) == target else 0.0


def make_policy(args):
    return PPOPolicy(
        args,
        gym.spaces.Box(low=-1.0, high=1.0, shape=(OBS_DIM,)),
        gym.spaces.Discrete(NUM_ACTIONS),
        device=torch.device("cpu"),
    )


def rollout_episode(policy, args, seed=0):
    rng = np.random.default_rng(seed)
    policy.use_training_context()
    policy.reset_rollout_states(np.ones(1, dtype=np.float32))

    rnn_actor = np.zeros((1, 1, 1), dtype=np.float32)
    rnn_critic = np.zeros((1, 1, 1), dtype=np.float32)
    masks = np.ones((1, 1), dtype=np.float32)

    obs_l, act_l, logp_l, val_l, query_l, rew_l = [], [], [], [], [], []
    for _ in range(T):
        obs = toy_observation(rng)
        values, actions, logp, rnn_actor, rnn_critic, query_mask = policy.get_actions(
            obs, rnn_actor, rnn_critic, masks
        )
        action = int(actions.reshape(-1)[0])
        obs_l.append(obs[0])
        act_l.append([action])
        logp_l.append([float(logp.reshape(-1)[0])])
        val_l.append([float(values.reshape(-1)[0])])
        query_l.append(float(query_mask.reshape(-1)[0]))
        rew_l.append(toy_reward(obs, action))

    gamma = float(getattr(args, "gamma", 0.99))
    lam = float(getattr(args, "gae_lambda", 0.8))

    values_np = np.asarray(val_l, dtype=np.float32).reshape(T)
    rewards_np = np.asarray(rew_l, dtype=np.float32)
    advantages = np.zeros(T, dtype=np.float32)
    running = 0.0
    for t in reversed(range(T)):
        next_value = values_np[t + 1] if t + 1 < T else 0.0
        delta = rewards_np[t] + gamma * next_value - values_np[t]
        running = delta + gamma * lam * running
        advantages[t] = running
    returns = advantages + values_np

    episode = {
        "obs": np.asarray(obs_l, dtype=np.float32),                 # [T, 77]
        "actions": np.asarray(act_l),                               # [T, 1]
        "returns": returns.reshape(T, 1).astype(np.float32),
        "advantages": advantages.reshape(T, 1).astype(np.float32),
        "value_preds": values_np.reshape(T, 1).astype(np.float32),
        "action_log_probs": np.asarray(logp_l, dtype=np.float32),   # [T, 1]
        "rnn_states_actor": np.zeros((T, 1, 1), dtype=np.float32),
        "rnn_states_critic": np.zeros((T, 1, 1), dtype=np.float32),
        "masks": np.ones((T, 1), dtype=np.float32),
        "query_mask": np.asarray(query_l, dtype=np.float32),        # [T]
    }
    return episode


def actor_delta(policy, before):
    after = torch.cat([p.detach().reshape(-1) for p in policy.actor.parameters()])
    return float((after - before).norm())


def main():
    torch.manual_seed(0)
    np.random.seed(0)

    args = get_config().parse_args([])
    args.cuda = False
    args.n_rollout_threads = 1
    args.num_env_steps = 1000           # short gate-anneal schedule for the demo
    args.q_gate_window_size = 64
    args.q_gate_window_min = 32

    # Roll out one episode with the released VJRL policy.
    rollout_policy = make_policy(args)
    episode = rollout_episode(rollout_policy, args, seed=0)
    print("episode: T=%d, query states=%d/%d"
          % (T, int(episode["query_mask"].sum()), T))
    print("  (a 32-step episode is still in the gate's cold-start warm-up, so every state is queried;\n"
          "   with a trained Q ensemble and a long trajectory the gate starts to hold actions)\n")

    for name, Trainer in (("VJRL-PPO", VJRLPPOTrainer), ("VJRL-NPG", VJRLNPGTrainer)):
        torch.manual_seed(0)
        np.random.seed(0)
        policy = make_policy(args)
        trainer = Trainer(args, torch.device("cpu"))
        before = torch.cat([p.detach().reshape(-1) for p in policy.actor.parameters()]).clone()

        policy.use_training_context()
        info = trainer.ppo_update(policy, [episode])

        print("%-9s updated=%s  policy_loss=%.4f  value_loss=%.4f  "
              "actor_step_norm=%.4f  actor_delta=%.6f"
              % (name, info["updated"], float(info["policy_loss"]),
                 float(info["value_loss"]), float(info["actor_grad_norm"]),
                 actor_delta(policy, before)))
        print("            critic_grad_norm=%.4f" % float(info["critic_grad_norm"]))

    print("\nDemo finished: the released code runs end-to-end on a synthetic task.")


if __name__ == "__main__":
    main()
