# -*- coding: utf-8 -*-
"""冒烟测试：用随机数据跑一遍 VJRL-NPG 的 ppo_update（验证自然梯度这条路能走通）。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import torch
import gym.spaces

from config import get_config
from algorithms.vjrl_ppo.ppo_policy import PPOPolicy
from algorithms.vjrl_npg.ppo_trainer import PPOTrainer

torch.manual_seed(0)
np.random.seed(0)

args = get_config().parse_args([])
args.cuda = False
device = torch.device("cpu")

obs_space = gym.spaces.Box(low=-1.0, high=1.0, shape=(77,))
act_space = gym.spaces.Discrete(10)

policy = PPOPolicy(args, obs_space, act_space, device=device)
trainer = PPOTrainer(args, device=device)

T = 8
query_mask = np.zeros(T)
query_mask[[0, 2, 5]] = 1.0
episode = {
    "obs": np.random.randn(T, 77).astype(np.float32),
    "actions": np.random.randint(0, 10, (T, 1)),
    "returns": np.random.randn(T, 1).astype(np.float32),
    "advantages": np.random.randn(T, 1).astype(np.float32),
    "value_preds": np.random.randn(T, 1).astype(np.float32),
    "action_log_probs": np.random.randn(T, 1).astype(np.float32),
    "rnn_states_actor": np.zeros((T, 1, 1), dtype=np.float32),
    "rnn_states_critic": np.zeros((T, 1, 1), dtype=np.float32),
    "masks": np.ones((T, 1), dtype=np.float32),
    "query_mask": query_mask,
}

before = torch.cat([p.detach().reshape(-1) for p in policy.actor.parameters()]).clone()

policy.use_training_context()
info = trainer.ppo_update(policy, [episode])

after = torch.cat([p.detach().reshape(-1) for p in policy.actor.parameters()])
delta = (after - before).norm().item()

print("updated:", info["updated"])
print("policy_loss:", float(info["policy_loss"]))
print("value_loss:", float(info["value_loss"]))
print("actor_grad_norm (natural):", info["actor_grad_norm"])
print("critic_grad_norm:", info["critic_grad_norm"])
print("actor parameter delta norm:", delta)
assert info["updated"] is True
assert delta > 0, "actor parameters did not change"
assert np.isfinite(info["actor_grad_norm"])
print("SMOKE TEST PASSED")
