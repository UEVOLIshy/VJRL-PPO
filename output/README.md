# Plotting data for the main comparison experiments

This folder contains the seed-level win-rate data used for the training-curve figures of the main
comparison experiments in the manuscript:

* **Core comparison** — training curves of the core comparison methods
  (`figures/fig6_training_curves_core.png`)
* **Extended comparison** — training curves of the comparison with sparse-reward and recent baselines
  (`figures/fig7_training_curves_extended.png`)

It also contains the two plotting scripts and the currently generated figure files.

---

## CSV files

There are **55 CSV files**: 11 methods × 5 independent training seeds, named
`<method>_<seed>_value.csv` (seed = 1…5).

| Column | Meaning |
|---|---|
| `Wall time` | Unix timestamp of the evaluation (not used for plotting) |
| `Step` | Environment (sampling) steps at the evaluation |
| `Value` | Evaluation win rate, in [0, 1] |

Method prefixes and their names in the paper:

| CSV prefix | Paper name |
|---|---|
| `vjrl` | VJRL-PPO (ours) |
| `vjrl_npg` | VJRL-NPG (ours) |
| `random_gate` | Random-Gate-PPO |
| `figar` | FiGAR |
| `sar` | SAR |
| `npg` | NPG |
| `ppo` | PPO |
| `rnd` | PPO+RND |
| `drnd` | PPO+DRND |
| `reward_shaping` | PPO+RS |
| `asi` | ASI |

### Processing and truncation

The plotting script truncates each method to the same number of evaluation points used for the
paper figures (the original `drawer.py` values):

| Method | Points used | Method | Points used |
|---|---:|---|---:|
| `sar` | 822 | `drnd` | 1000 |
| `figar` | 843 | `rnd` | 800 |
| `vjrl` | 880 | `npg` | 800 |
| `vjrl_npg` | 800 | `reward_shaping` | 800 |
| `asi` | 250 | `ppo` | 800 |
| `random_gate` | 893 | | |

For each method, the win rate is clipped to [0, 1]. The solid curve is the mean over the five
seeds; the shaded band is the 95% confidence interval (t distribution, df = 4) of the mean. Both
the mean and the interval bounds are smoothed with a Savitzky–Golay filter (window 21, order 3)
for display. As in the original analysis, curves are averaged by evaluation index (no resampling
onto a common step grid). The final win-rate numbers in the paper's Table 4 are the mean and
95% CI half-width computed from the last 50 points of each truncated series.

The five training runs for some methods were logged on slightly different step grids; the
evaluation-index averaging described above is the convention used for the paper.

`vjrl_npg_1_value.csv` and `vjrl_npg_2_value.csv` originally had trailing rows whose `Wall time`
and `Step` fields were empty. Those trailing rows were removed (178 and 66 rows, respectively);
all values within the first 800 rows were untouched.

---

## Scripts

| File | Role |
|---|---|
| `plot_paper_figures.py` | Generates the two comparison figures below from the CSVs (clean implementation of the `drawer.py` styling). |
| `drawer.py` | Original development script; it plots all 11 methods in a single figure. Kept for provenance. |

Run:

```bash
pip install -r ../requirements-plot.txt   # pandas, scipy, matplotlib
python plot_paper_figures.py              # writes figures/fig6_*.png and figures/fig7_*.png
python plot_paper_figures.py --which core # core comparison only
```

Outputs:

| File | Content |
|---|---|
| `figures/fig6_training_curves_core.png` | Core comparison curves |
| `figures/fig7_training_curves_extended.png` | Extended comparison curves |

---

## Not included

The data behind the remaining figures (Q-ensemble reliability, ablation curves, case study, and the 3D
trajectory rendering) are not included here; they are available from the corresponding author
upon reasonable request. Training code for the proposed method is in the parent folder.

The content of this folder is released under the repository's Academic Use License.
