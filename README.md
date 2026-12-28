# VJRL-PPO — Reference Implementation

Code for the manuscript **"Composite-Policy Action Values for Adaptive Decision Timing in
Beyond-Visual-Range Air Combat"** (under review at *Drones*).

This repository contains the implementation of the proposed value-based adaptive policy-querying
framework: the composite-policy action-value formulation, the query–hold decision gate, the
action-conditioned Q ensemble, and the query-restricted PPO trainer. It also contains the
**VJRL-NPG** variant, which shares everything with VJRL-PPO and only replaces the policy optimizer
by a Natural Policy Gradient (NPG) update.

---

## What is included / not included

**Included**

- `algorithms/vjrl_ppo/` — the proposed framework (gate, Q ensemble, PPO trainer).
- `algorithms/vjrl_npg/` — the VJRL-NPG variant (NPG policy optimizer; same gate, Q ensemble,
  audit queries and query-restricted optimization).
- `algorithms/utils/` — the modules imported by the above (network blocks, replay buffer,
  action distributions).
- `config.py` — the argument schema (only the groups required by the proposed method).
- `demo/demo_toy_task.py` — a tiny synthetic-task demo (no simulator required).
- `tests/smoke_vjrl_npg.py` — a synthetic smoke test of the VJRL-NPG update.
- `output/` — the seed-level win-rate CSV files for the 11 compared methods (5 seeds each),
  and `plot_paper_figures.py`, which generates the training-curve figures for the main
  comparison experiments; see `output/README.md`.
- `skills/sci-paper-toolkit/` — a portable public agent skill and zero-dependency SCI
  manuscript drafting/auditing toolkit (v2.2.0, implementing the v2.1 ruleset).
- `LICENSE` — Academic Use License (academic, non-commercial use only).

**Not included**

- The self-developed JSBSim-based BVR air-combat simulation platform.
- Baseline algorithms (PPO, NPG, PPO+RND, PPO+DRND, FiGAR, ASI, SAR, PPO+RS, Random-Gate-PPO).
- Training/evaluation drivers, scenario files, raw training logs, and the data behind
  the remaining figures.

These are not released because the simulation platform is proprietary. They are available from the
corresponding author upon reasonable request. The data supporting the main comparison experiments
are publicly available in `output/`.

---

## Repository structure

| File | Role |
|---|---|
| `algorithms/vjrl_ppo/ppo_policy.py` | Composite-policy action-value estimation (Q ensemble), query–hold decision gate, the actor/wrapper logic |
| `algorithms/vjrl_ppo/ppo_trainer.py` | Query-restricted PPO optimization, Q-ensemble updates, integrated training procedure (Algorithm 1) |
| `algorithms/vjrl_ppo/ppo_actor.py` | PPO actor network |
| `algorithms/vjrl_ppo/ppo_critic.py` | PPO critic network |
| `algorithms/vjrl_npg/ppo_trainer.py` | VJRL-NPG trainer: inherits the VJRL-PPO trainer and replaces the actor step with a natural-gradient step, using the same query-state filtering |
| `algorithms/vjrl_npg/ppo_policy.py` | Re-export of the VJRL policy (VJRL-NPG uses the same policy object) |
| `algorithms/utils/buffer.py` | Rollout / replay buffers |
| `algorithms/utils/{mlp,gru,flatten,act,distributions,normalization,utils}.py` | Network building blocks, action distributions, helpers |
| `config.py` | Argument parser (hyperparameters) |
| `tests/smoke_vjrl_npg.py` | Synthetic smoke test (random data, no simulator) |
| `demo/demo_toy_task.py` | Toy-task demo: 77-dim / 10-action synthetic task, one rollout + one update for VJRL-PPO and VJRL-NPG |
| `output/*_value.csv` | Seed-level win-rate logs (55 files: 11 methods × 5 seeds) |
| `output/plot_paper_figures.py` | Plotting script for the core and extended comparison curves |
| `output/figures/fig6_training_curves_core.png` | Core-method comparison curves |
| `output/figures/fig7_training_curves_extended.png` | Extended-baseline comparison curves |
| `requirements-plot.txt` | Extra packages for the plotting script |

---

## Requirements

```
python >= 3.7
torch==1.12.1
numpy==1.21.6
gym==0.21.0
```

The plotting script in `output/` additionally requires `pandas`, `scipy` and `matplotlib`
(see `requirements-plot.txt`).

---

## Usage

```python
import torch
from config import get_config
from algorithms.vjrl_ppo.ppo_trainer import PPOTrainer

args = get_config().parse_args([])   # defaults follow the paper's setting
trainer = PPOTrainer(args, torch.device("cpu"))
```

`PPOTrainer(args, device)` expects an `argparse.Namespace` produced by `config.get_config()`.
The trainer is driven by an external rollout loop that supplies observations and receives discrete
actions; that loop is part of the training harness, which is not released (see above).

### VJRL-NPG variant

```python
from algorithms.vjrl_npg.ppo_trainer import PPOTrainer as NPGTrainer

npg_trainer = NPGTrainer(args, torch.device("cpu"))
```

VJRL-NPG is a drop-in replacement for the VJRL-PPO trainer (`--algorithm-name vjrl_npg`). It inherits
the whole VJRL trainer and overrides only the policy-gradient step:

1. build the same query-restricted minibatch (selected by `query_mask`);
2. `g = grad_theta E[log pi(a|s) * A]`, with advantages normalised over the query states;
3. natural gradient `d = F^{-1} g` by conjugate gradients with Fisher damping;
4. `theta <- theta + npg_step_size * d`;
5. the critic is updated exactly as in VJRL-PPO.

The relevant hyperparameters are `--cg-iters` (default 10), `--damping` (default 1e-3) and
`--npg-step-size` (default 1e-3). The natural-gradient step follows the NPG baseline implementation
of the paper (`algorithms/npg` of the original code base, not included here).

### Ablation switches (paper Table 3 / Section 4)

| Switch | Effect |
|---|---|
| `--q-beta 0.0` | removes the ensemble-disagreement term (`VJRL-PPO-NoUnc`) |
| `--q-audit-prob 0.0` | disables training-time audit queries (`VJRL-PPO-NoAudit`) |
| `--q-use-composite-policy-target False` | uses a PPO-only Q target |
| `--q-gate-window-size`, `--q-gate-window-min` | sliding-window quantile threshold |

Other hyperparameters (`--hidden-size`, `--lr`, `--gamma`, `--n-rollout-threads`, …) follow the
generic PPO configuration in `config.py`.

---

## Quick demo (no simulator required)

```bash
python demo/demo_toy_task.py
```

This script builds a **synthetic toy task** with the same interface sizes as the real
environment (77-dim observation, 10 discrete actions; the first 10 entries hold a one-hot
target action), rolls out one 32-step episode with the released VJRL policy, and runs one
query-restricted update with **VJRL-PPO** and one with **VJRL-NPG**.

It prints the update diagnostics, e.g.:

```
episode: T=32, query states=32/32
VJRL-PPO  updated=True  policy_loss=0.0000  value_loss=0.5920  actor_step_norm=1.7195 ...
VJRL-NPG  updated=True  policy_loss=-0.0002 value_loss=0.5920  actor_step_norm=0.4882 ...
```

Note that it is only a smoke demo: the task is synthetic, the episode is short (still inside the
gate's cold-start warm-up), and it does **not** reproduce any result from the paper.

A lighter test is `tests/smoke_vjrl_npg.py`, which checks the NPG update path on synthetic data.

---

## License

Released under the **Academic Use License** (see `LICENSE`): academic research, teaching and other
non-commercial use only. Commercial use requires prior written permission from the copyright holders.

---

## Citation

If you use this code, please cite the manuscript:

> H. Shi, S. Li, Y. Tian, Z. Yang, S. Li, C. Zhang, Y. Xu, Y. Zhou.
> *Composite-Policy Action Values for Adaptive Decision Timing in Beyond-Visual-Range Air Combat.*
> Manuscript under review, *Drones* (MDPI).

---

## Contact

Corresponding author: Yaoming Zhou — zhouyaoming@buaa.edu.cn
School of Aeronautic Science and Engineering, Beihang University, Beijing, China.
