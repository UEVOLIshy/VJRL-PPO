# -*- coding: utf-8 -*-
"""
Plot the win-rate learning curves of the two training-curve figures.

Main comparison experiments:
  Core comparison      "Training curves of the core comparison methods."
                       7 curves: VJRL-PPO, VJRL-NPG, Random-Gate-PPO, FiGAR, SAR, NPG, PPO
  Extended comparison  "Training curves of the comparison with sparse-reward and
                       extended baselines."
                       6 curves: VJRL-PPO, PPO, PPO+RND, PPO+DRND, PPO+RS, ASI

Input : the 55 CSV files in this directory (11 methods x 5 seeds),
        columns: Wall time,Step,Value
Output: figures/fig6_training_curves_core.png
        figures/fig7_training_curves_extended.png

The processing follows the original drawer.py:
  - truncate each method to its fixed number of evaluation points,
  - clip the win rate to [0, 1],
  - mean and 95% CI (t distribution, df = 4) over the five seeds,
  - Savitzky-Golay smoothing (window 21, order 3) for display.

Usage:
    python plot_paper_figures.py             # both figures
    python plot_paper_figures.py --which core
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from scipy.signal import savgol_filter
from scipy import stats


HERE = Path(__file__).resolve().parent
OUT_DIR = HERE / "figures"

N_SEEDS = 5
CONFIDENCE = 0.95
WINDOW = 21
POLYORDER = 3

# Number of evaluation points used for each method (same as drawer.py).
DATA_LENGTH = {
    "sar": 822,
    "figar": 843,
    "vjrl": 880,
    "vjrl_npg": 800,
    "asi": 250,
    "drnd": 1000,
    "rnd": 800,
    "npg": 800,
    "reward_shaping": 800,
    "ppo": 800,
    "random_gate": 893,
}

# label, colour, zorder (as in the original drawer.py)
STYLE = {
    "vjrl": ("VJRL-PPO", "#C71585", 5),
    "vjrl_npg": ("VJRL-NPG", "#118ab2", 4),
    "random_gate": ("Random-Gate-PPO", "#59321D", 3),
    "figar": ("FiGAR", "#5e548e", 3),
    "sar": ("SAR", "#2B4832", 3),
    "npg": ("NPG", "#798223", 3),
    "ppo": ("PPO", "#355473", 3),
    "rnd": ("PPO+RND", "#BB6F32", 3),
    "drnd": ("PPO+DRND", "#2a9d8f", 3),
    "reward_shaping": ("PPO+RS", "#9f86c0", 3),
    "asi": ("ASI", "#b56576", 3),
}

CORE = ["vjrl", "vjrl_npg", "random_gate", "figar", "sar", "npg", "ppo"]
EXTENDED = ["vjrl", "ppo", "rnd", "drnd", "reward_shaping", "asi"]


def load_curve(method):
    """Return x (10^6 steps), mean, ci_half, and the smoothed display curves."""
    n = DATA_LENGTH[method]
    frames = [pd.read_csv(HERE / f"{method}_{i + 1}_value.csv") for i in range(N_SEEDS)]
    values = np.array([
        np.clip(frame["Value"].to_numpy(dtype=float)[:n], 0.0, 1.0)
        for frame in frames
    ])
    x = frames[0]["Step"].to_numpy(dtype=float)[:n] / 1e6

    mean = values.mean(axis=0)
    std = values.std(axis=0, ddof=1)
    t_value = stats.t.ppf((1.0 + CONFIDENCE) / 2.0, N_SEEDS - 1)
    ci_half = t_value * std / np.sqrt(N_SEEDS)
    upper = np.clip(mean + ci_half, 0.0, 1.0)
    lower = np.clip(mean - ci_half, 0.0, 1.0)

    mean_s = savgol_filter(mean, WINDOW, POLYORDER)
    upper_s = savgol_filter(upper, WINDOW, POLYORDER)
    lower_s = savgol_filter(lower, WINDOW, POLYORDER)
    return x, mean_s, upper_s, lower_s, mean, ci_half


def setup_style():
    plt.rcParams.update({
        "font.family": "sans-serif",
        "mathtext.fontset": "stix",
        "axes.unicode_minus": False,
        "font.size": 7.5,
        "axes.labelsize": 10,
        "axes.titlesize": 10,
        "legend.fontsize": 10,
        "xtick.labelsize": 10,
        "ytick.labelsize": 10,
        "figure.dpi": 600,
        "savefig.dpi": 600,
        "figure.autolayout": True,
    })


def plot_group(methods, out_path):
    fig, ax = plt.subplots(figsize=(6, 4.5), dpi=300)

    curves = {m: load_curve(m) for m in methods}

    for m in methods:
        label, color, zorder = STYLE[m]
        x, mean_s, upper_s, lower_s, _, _ = curves[m]
        ax.plot(x, mean_s, label=label, lw=1.8, color=color, zorder=zorder)

    for m in methods:
        _, color, _ = STYLE[m]
        x, _, upper_s, lower_s, _, _ = curves[m]
        ax.fill_between(x, lower_s, upper_s, alpha=0.2, facecolor=color,
                        edgecolor="none", zorder=2)

    ax.yaxis.set_major_formatter(PercentFormatter(xmax=1.0, decimals=0))
    ax.set_ylim(0, 1)
    ax.set_xlim(0, 90)
    ax.tick_params(axis="both", direction="in", which="both",
                   top=True, right=True, length=4, width=0.8)
    ax.set_xlabel(r"Sampling steps ($10^6$)", fontsize=11, labelpad=8)
    ax.set_ylabel("Win rate", fontsize=11, labelpad=8)
    ax.grid(linestyle="--", alpha=0.35, linewidth=0.7, zorder=1)
    ax.legend(loc="upper left", frameon=False, fontsize=10,
              handletextpad=0.4, handlelength=1.8)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, bbox_inches="tight", dpi=1000,
                facecolor="white", edgecolor="none")
    plt.close(fig)
    return curves


def print_final_rates(curves):
    print("%-14s %10s %10s" % ("method", "final mean", "95% CI half"))
    seen = set()
    for m, (_, _, _, _, mean, ci_half) in curves.items():
        if m in seen:
            continue
        seen.add(m)
        print("%-14s %10.2f %10.2f"
              % (STYLE[m][0], 100 * mean[-50:].mean(), 100 * ci_half[-50:].mean()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--which", choices=["core", "extended", "both"],
                        default="both")
    args = parser.parse_args()

    setup_style()
    if args.which in ("core", "both"):
        curves = plot_group(CORE, OUT_DIR / "fig6_training_curves_core.png")
        print("wrote", OUT_DIR / "fig6_training_curves_core.png")
        print_final_rates(curves)
    if args.which in ("extended", "both"):
        curves = plot_group(EXTENDED, OUT_DIR / "fig7_training_curves_extended.png")
        print("wrote", OUT_DIR / "fig7_training_curves_extended.png")
        print_final_rates(curves)


if __name__ == "__main__":
    main()
