#!/usr/bin/env python3
"""Zero-dependency Statistical Reporting Helper for RL & Engineering Benchmarks (Python 3.7+).

Implements key practices from Henderson et al. (2018), Colas et al. (2018), and
Agarwal et al. (rliable, NeurIPS 2021) using stdlib only:
  - Mean, SD (sample, ddof=1), median, quartiles (Q1/Q3) and IQR (linear
    interpolation, numpy "linear"/R type 7), and Interquartile Mean (IQM)
  - 95% Student-t CI (exact t_0.975 table for df=1..30)
  - Non-parametric bootstrap 95% CI (percentile method, fixed seed)
  - Optional [low, high] clipping check (prints raw unclipped bounds too!)
  - Two-group delta, CI-overlap detection, and Welch's t-statistic / Satterthwaite df
    (never returns `inf`: zero variance in both groups yields welch_t = null)
  - Optional --paired analysis: paired-seed mean difference, paired Student-t 95% CI,
    paired t-statistic and two-sided p-value, plus Holm-Bonferroni adjusted p-values
    across all pairwise comparisons (ASSUMES aligned seed order: the i-th score of
    every method comes from the same seed/run index)

JSON input format for --scores-json:
    {"MethodA": [seed1_score, seed2_score, ...], "MethodB": [seed1_score, ...]}
  Every value MUST be a list of per-seed numbers; a bare scalar such as
  {"nominal": 0.62} is rejected with an explanatory error (never a TypeError).

Usage:
  python stats_check.py --scores 88.2,91.0,70.5,95.4,72.4 --clip 0,100
  python stats_check.py --scores-json results.json --clip 0,100 --resamples 10000
  python stats_check.py --scores-json results.json --paired --resamples 10000
  python stats_check.py --demo
"""

from __future__ import print_function

import argparse
import json
import math
import random
import sys
from typing import Dict, List, Optional, Tuple

VERSION = "2.2.0"


# Two-tailed 95% Student-t critical values t_{0.975, df} for df = 1..30
T_CRIT_95 = {
    1: 12.7062, 2: 4.3027, 3: 3.1824, 4: 2.7764, 5: 2.5706,
    6: 2.4469, 7: 2.3646, 8: 2.3060, 9: 2.2622, 10: 2.2281,
    11: 2.2010, 12: 2.1788, 13: 2.1604, 14: 2.1448, 15: 2.1314,
    16: 2.1199, 17: 2.1098, 18: 2.1009, 19: 2.0930, 20: 2.0860,
    21: 2.0796, 22: 2.0739, 23: 2.0687, 24: 2.0639, 25: 2.0595,
    26: 2.0555, 27: 2.0518, 28: 2.0484, 29: 2.0452, 30: 2.0423,
}

ZERO_VAR_WARNING = "undefined (zero variance in both groups)"


def t_crit_95(df: int) -> float:
    if df <= 0:
        return float("nan")
    if df in T_CRIT_95:
        return T_CRIT_95[df]
    return 1.95996 + 2.37228 / float(df)


def mean(xs: List[float]) -> float:
    return sum(xs) / float(len(xs))


def sample_var(xs: List[float]) -> float:
    n = len(xs)
    if n < 2:
        return 0.0
    m = mean(xs)
    return sum((x - m) ** 2 for x in xs) / float(n - 1)


def percentile(sorted_xs: List[float], p: float) -> float:
    """Linear-interpolation percentile (R type 7 / numpy 'linear')."""
    if not sorted_xs:
        return float("nan")
    if len(sorted_xs) == 1:
        return sorted_xs[0]
    k = (len(sorted_xs) - 1) * (p / 100.0)
    f = int(math.floor(k))
    c = int(math.ceil(k))
    if f == c:
        return sorted_xs[f]
    return sorted_xs[f] * (c - k) + sorted_xs[c] * (k - f)


def quartiles(sorted_xs: List[float]) -> Tuple[float, float, float]:
    """Return (q1, q3, iqr_width = q3 - q1) using linear interpolation."""
    q1 = percentile(sorted_xs, 25.0)
    q3 = percentile(sorted_xs, 75.0)
    return q1, q3, q3 - q1


def iqm(xs: List[float]) -> float:
    """Interquartile Mean (rliable): trimmed mean of middle 50% of runs."""
    s = sorted(xs)
    n = len(s)
    if n < 4:
        return mean(s)
    lo = n * 0.25
    hi = n * 0.75
    total = 0.0
    weight = 0.0
    for idx, val in enumerate(s):
        a = max(float(idx), lo)
        b = min(float(idx + 1), hi)
        if b > a:
            w = b - a
            total += val * w
            weight += w
    return total / weight if weight > 0 else mean(s)


def bootstrap_ci(xs: List[float], stat_fn, resamples: int = 10000, seed: int = 0) -> Tuple[float, float]:
    rng = random.Random(seed)
    n = len(xs)
    vals = []
    for _ in range(resamples):
        sample = [xs[rng.randrange(n)] for _ in range(n)]
        vals.append(stat_fn(sample))
    vals.sort()
    return percentile(vals, 2.5), percentile(vals, 97.5)


# ---------------------------------------------------------------------------
# Student-t two-sided p-value (regularized incomplete beta, stdlib only)
# ---------------------------------------------------------------------------

def _betacf(a: float, b: float, x: float) -> float:
    """Continued fraction for the incomplete beta function (Lentz's method)."""
    max_iter = 200
    eps = 3.0e-12
    fpmin = 1.0e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def _betai(a: float, b: float, x: float) -> float:
    """Regularized incomplete beta I_x(a, b)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lbt = (math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
           + a * math.log(x) + b * math.log(1.0 - x))
    bt = math.exp(lbt)
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def student_t_two_sided_p(t_stat: Optional[float], df: Optional[float]) -> Optional[float]:
    """Exact two-sided p-value for Student-t via the incomplete beta function."""
    if t_stat is None or df is None:
        return None
    if not (math.isfinite(t_stat) and math.isfinite(df)) or df <= 0:
        return None
    x = float(df) / (float(df) + float(t_stat) * float(t_stat))
    p = _betai(float(df) / 2.0, 0.5, x)
    if not math.isfinite(p):
        return None
    return max(0.0, min(1.0, p))


def summarize(xs: List[float], clip: Optional[Tuple[float, float]] = None,
              resamples: int = 10000, seed: int = 0) -> Dict[str, object]:
    n = len(xs)
    s = sorted(xs)
    m = mean(xs)
    sd = math.sqrt(sample_var(xs))
    se = sd / math.sqrt(float(n)) if n > 0 else 0.0
    hw_t = t_crit_95(n - 1) * se if n >= 2 else 0.0
    t_lo, t_hi = m - hw_t, m + hw_t
    b_lo, b_hi = bootstrap_ci(xs, mean, resamples=resamples, seed=seed)
    q_val = iqm(xs)
    iqm_lo, iqm_hi = bootstrap_ci(xs, iqm, resamples=resamples, seed=seed + 1)
    q1, q3, iqr_width = quartiles(s)

    res = {
        "n": n,
        "mean": round(m, 4),
        "sd": round(sd, 4),
        "median": round(percentile(s, 50.0), 4),
        "q1": round(q1, 4),
        "q3": round(q3, 4),
        "iqr": round(iqr_width, 4),
        "iqr_width": round(iqr_width, 4),
        "iqm": round(q_val, 4),
        "student_t_halfwidth_95": round(hw_t, 4),
        "student_t_ci_95_raw": [round(t_lo, 4), round(t_hi, 4)],
        "bootstrap_ci_95": [round(b_lo, 4), round(b_hi, 4)],
        "iqm_bootstrap_ci_95": [round(iqm_lo, 4), round(iqm_hi, 4)],
    }
    if clip is not None:
        lo_c, hi_c = clip
        clipped = (t_lo < lo_c) or (t_hi > hi_c)
        res["student_t_ci_95_clipped"] = [round(max(lo_c, t_lo), 4), round(min(hi_c, t_hi), 4)]
        res["was_clipped"] = clipped
        if clipped:
            res["note"] = "Raw Student-t CI exceeds [{0}, {1}]; report raw bounds in table footnote!".format(lo_c, hi_c)
    return res


def compare_paired(a: List[float], b: List[float], alpha: float = 0.05) -> Dict[str, object]:
    """Paired-seed comparison: d_i = a_i - b_i, requiring aligned seed order."""
    n = len(a)
    diffs = [a[i] - b[i] for i in range(n)]
    md = mean(diffs)
    sd_d = math.sqrt(sample_var(diffs))
    se_d = sd_d / math.sqrt(float(n)) if n > 0 else 0.0
    df_p = n - 1
    note = None
    t_p = None  # type: Optional[float]
    p_p = None  # type: Optional[float]
    if se_d <= 0.0:
        if abs(md) <= 1e-12:
            note = "undefined (zero variance in paired differences; identical arrays)"
        else:
            note = "undefined (zero variance in paired differences; constant non-zero shift)"
        ci_lo, ci_hi = md, md
    else:
        t_p = md / se_d
        p_p = student_t_two_sided_p(t_p, df_p)
        hw = t_crit_95(df_p) * se_d
        ci_lo, ci_hi = md - hw, md + hw
    return {
        "assumes_aligned_seed_order": True,
        "n": n,
        "mean_diff": round(md, 4),
        "sd_diff": round(sd_d, 4),
        "se_diff": round(se_d, 4),
        "paired_t": round(t_p, 4) if t_p is not None else None,
        "df": df_p,
        "p_value": round(p_p, 6) if p_p is not None else None,
        "ci_95": [round(ci_lo, 4), round(ci_hi, 4)],
        "ci_95_halfwidth": round((ci_hi - ci_lo) / 2.0, 4),
        "note": note,
        "holm_rank": None,
        "holm_tests": None,
        "p_value_holm": None,
        "significant_holm_0.05": False,
    }


def compare_two(name_a: str, a: List[float], name_b: str, b: List[float],
                paired: bool = False) -> Dict[str, object]:
    ma, mb = mean(a), mean(b)
    va, vb = sample_var(a), sample_var(b)
    na, nb = float(len(a)), float(len(b))
    se_sq = va / na + vb / nb
    se = math.sqrt(se_sq) if se_sq > 0 else 0.0
    denom = ((va / na) ** 2 / max(1.0, na - 1.0)) + ((vb / nb) ** 2 / max(1.0, nb - 1.0))

    welch_warning = None  # type: Optional[str]
    t_stat = None  # type: Optional[float]
    df = None  # type: Optional[float]
    if se <= 0.0 or denom <= 0.0:
        # Both groups constant (or zero variance): Welch's t is 0/0 -> undefined.
        # NEVER emit +inf; report JSON null + an explicit warning instead.
        welch_warning = ZERO_VAR_WARNING
    else:
        t_stat = (ma - mb) / se
        df = (se_sq ** 2 / denom) if denom > 0 else None
        if t_stat is not None and not math.isfinite(t_stat):
            t_stat = None
            welch_warning = ZERO_VAR_WARNING
        if df is not None and not math.isfinite(df):
            df = None
            if welch_warning is None:
                welch_warning = ZERO_VAR_WARNING

    ha = t_crit_95(len(a) - 1) * math.sqrt(va / na) if len(a) >= 2 else 0.0
    hb = t_crit_95(len(b) - 1) * math.sqrt(vb / nb) if len(b) >= 2 else 0.0
    ov = not ((ma + ha < mb - hb) or (mb + hb < ma - ha))
    ci_msg = (
        "95% Student-t CIs overlap; avoid claiming definitive statistical separation."
        if ov else "95% Student-t CIs do not overlap (still report sample size and run permutation/bootstrap test)."
    )
    if welch_warning is not None:
        warning = "Welch t {0}; {1}".format(welch_warning, ci_msg)
    else:
        warning = ci_msg

    res = {
        "pair": "{0} vs {1}".format(name_a, name_b),
        "delta_mean": round(ma - mb, 4),
        "welch_t": round(t_stat, 4) if t_stat is not None else None,
        "welch_df": round(df, 2) if df is not None else None,
        "welch_warning": welch_warning,
        "student_t_95_ci_overlap": ov,
        "warning": warning,
    }
    if paired:
        res["paired"] = compare_paired(a, b)
    return res


def apply_holm_bonferroni(pairwise: List[Dict[str, object]], alpha: float = 0.05) -> Dict[str, object]:
    """Holm-Bonferroni step-down adjustment over all pairwise paired tests."""
    tests = []  # type: List[Tuple[int, float]]
    for idx, rec in enumerate(pairwise):
        pr = rec.get("paired")
        if isinstance(pr, dict) and pr.get("p_value") is not None:
            tests.append((idx, float(pr["p_value"])))
    m = len(tests)
    order = sorted(tests, key=lambda x: x[1])
    running = 0.0
    adj = {}  # type: Dict[int, Tuple[int, float]]
    for rank, (idx, p) in enumerate(order, 1):
        val = min(1.0, p * float(m - rank + 1))
        running = max(running, val)
        adj[idx] = (rank, running)
    for idx, rec in enumerate(pairwise):
        pr = rec.get("paired")
        if not isinstance(pr, dict):
            continue
        pr["holm_tests"] = m
        if idx in adj:
            rank, adj_p = adj[idx]
            pr["holm_rank"] = rank
            pr["p_value_holm"] = round(adj_p, 6)
            pr["significant_holm_0.05"] = bool(adj_p < alpha)
        else:
            pr["holm_rank"] = None
            pr["p_value_holm"] = None
            pr["significant_holm_0.05"] = False
    return {
        "enabled": True,
        "assumption": "aligned seed order (row i = same seed/run index in every method)",
        "paired_test": "two-sided paired Student-t on per-seed differences",
        "multiplicity": "Holm-Bonferroni step-down across all pairwise comparisons",
        "alpha": alpha,
        "n_tests": m,
    }


def _scalar_repr(v: object) -> str:
    try:
        return "{0!r} ({1})".format(v, type(v).__name__)
    except Exception:
        return "(unprintable)"


def load_scores_json(path: str) -> Dict[str, List[float]]:
    """Load and validate {method: [seed_scores...]}; raise ValueError with a clear hint."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            raw = json.load(f)
    except (OSError, IOError) as exc:
        raise ValueError("cannot read scores JSON '{0}': {1}".format(path, exc))
    except json.JSONDecodeError as exc:
        raise ValueError("scores JSON '{0}' is not valid JSON: {1}".format(path, exc))
    if not isinstance(raw, dict):
        raise ValueError(
            "scores JSON must be an object mapping method name -> list of per-seed numbers, "
            "got {0}. Expected format: {{\"Proposed\": [88.2, 91.0, ...], \"Baseline\": [34.0, ...]}}.".format(
                type(raw).__name__))
    data = {}  # type: Dict[str, List[float]]
    for k, v in raw.items():
        if isinstance(v, dict) or not isinstance(v, (list, tuple)):
            raise ValueError(
                "scores for method '{0}' must be a JSON list of per-seed numbers, got {1}. "
                "Do not pass a single scalar summary value; pass the raw per-seed scores instead, e.g. "
                "{{\"{0}\": [score_seed1, score_seed2, ...]}}.".format(k, _scalar_repr(v)))
        if len(v) == 0:
            raise ValueError(
                "scores for method '{0}' are an empty list; provide at least one per-seed score, e.g. "
                "{{\"{0}\": [score_seed1, score_seed2, ...]}}.".format(k))
        vals = []  # type: List[float]
        for i, x in enumerate(v):
            if isinstance(x, bool) or not isinstance(x, (int, float)):
                raise ValueError(
                    "scores for method '{0}': element #{1} is {2}; every entry must be a JSON number "
                    "(one scalar per seed).".format(k, i, _scalar_repr(x)))
            fx = float(x)
            if not math.isfinite(fx):
                raise ValueError(
                    "scores for method '{0}': element #{1} is non-finite ({2!r}).".format(k, i, x))
            vals.append(fx)
        data[k] = vals
    if not data:
        raise ValueError(
            "scores JSON object is empty; expected {{\"Method\": [seed_scores...]}}.")
    return data


def parse_scores_arg(scores_arg: str) -> List[float]:
    vals = []  # type: List[float]
    parts = [x.strip() for x in scores_arg.split(",")]
    if not any(parts):
        raise ValueError("--scores is empty; pass comma-separated numbers, e.g. 88.2,91.0,70.5")
    for i, p in enumerate(parts):
        if not p:
            raise ValueError("--scores has an empty element at position {0}; expected comma-separated numbers.".format(i))
        try:
            fx = float(p)
        except ValueError:
            raise ValueError("--scores element #{0} is not a number: '{1}'".format(i, p))
        if not math.isfinite(fx):
            raise ValueError("--scores element #{0} is non-finite: '{1}'".format(i, p))
        vals.append(fx)
    return vals


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Statistical reporting helper for stochastic RL/engineering runs "
                    "(Python 3.7+, stdlib only).",
        epilog=(
            "JSON input format: {\"Method\": [seed1_score, seed2_score, ...], ...}. "
            "Values must be lists of per-seed numbers (bare scalars are rejected). "
            "--paired assumes ALIGNED SEED ORDER: the i-th score of every method must come "
            "from the same seed/run index; all methods must have equal n >= 2. "
            "With --paired, the report adds per-seed mean differences, paired Student-t 95% CIs, "
            "paired t-statistics, two-sided p-values and Holm-Bonferroni adjusted p-values/flags "
            "across all pairwise comparisons."
        ),
    )
    parser.add_argument("--scores", default=None, help="Comma-separated numeric scores for one method")
    parser.add_argument("--scores-json", default=None,
                        help="JSON file mapping method_name -> [seed_scores...] (list per method)")
    parser.add_argument("--clip", default=None, help="Optional bounds low,high e.g. 0,100")
    parser.add_argument("--resamples", type=int, default=10000, help="Bootstrap resamples (default: 10000)")
    parser.add_argument("--seed", type=int, default=0, help="RNG seed for bootstrap (default: 0)")
    parser.add_argument("--paired", action="store_true",
                        help="Add paired-seed analysis (paired Student-t CI/t/p + Holm-Bonferroni). "
                             "IMPORTANT: assumes aligned seed order (i-th score = same seed for every "
                             "method) and equal n >= 2 per method; omit if seeds are not aligned.")
    parser.add_argument("--alpha", type=float, default=0.05,
                        help="Significance level for Holm-Bonferroni adjusted flags (default: 0.05)")
    parser.add_argument("--demo", action="store_true", help="Run synthetic demonstration")
    parser.add_argument("--version", action="version", version="stats_check.py %s" % VERSION)
    args = parser.parse_args(argv)

    clip = None  # type: Optional[Tuple[float, float]]
    if args.clip:
        try:
            lo_s, hi_s = args.clip.split(",")
            clip = (float(lo_s), float(hi_s))
        except Exception:
            sys.stderr.write("ERROR: --clip must be 'low,high' (e.g. 0,100), got %r\n" % args.clip)
            return 2

    if args.resamples < 10:
        sys.stderr.write("ERROR: --resamples must be >= 10 (got %d)\n" % args.resamples)
        return 2

    data = {}  # type: Dict[str, List[float]]
    if args.demo:
        data = {
            "Proposed (n=5)": [88.2, 91.0, 62.5, 95.4, 80.4],
            "RandomGate (n=5)": [34.0, 58.2, 49.0, 29.1, 55.8],
            "FullQuery (n=5)": [9.5, 22.1, 14.0, 8.2, 18.6],
        }
        clip = clip or (0.0, 100.0)
    elif args.scores_json:
        try:
            data = load_scores_json(args.scores_json)
        except ValueError as exc:
            sys.stderr.write("ERROR: %s\n" % exc)
            return 2
    elif args.scores:
        try:
            data["Method"] = parse_scores_arg(args.scores)
        except ValueError as exc:
            sys.stderr.write("ERROR: %s\n" % exc)
            return 2
    else:
        parser.error("Provide --scores, --scores-json, or --demo")

    names = list(data.keys())

    if args.paired:
        ns = dict((n, len(data[n])) for n in names)
        bad = [n for n in names if ns[n] < 2]
        if bad:
            sys.stderr.write(
                "ERROR: --paired requires at least 2 aligned seed scores per method; "
                "method(s) with n < 2: %s.\n" % ", ".join("%s (n=%d)" % (n, ns[n]) for n in bad))
            return 2
        if len(set(ns.values())) > 1:
            sys.stderr.write(
                "ERROR: --paired requires the SAME number of aligned seed scores for every method; got %s. "
                "Omit --paired (use unpaired Welch analysis) or align the seeds.\n" % (
                    ", ".join("%s (n=%d)" % (n, ns[n]) for n in names)))
            return 2

    out = {"summaries": {}, "pairwise": []}  # type: Dict[str, object]
    summaries = out["summaries"]  # type: Dict[str, object]
    pairwise = out["pairwise"]  # type: List[Dict[str, object]]
    for name in names:
        summaries[name] = summarize(data[name], clip=clip, resamples=args.resamples, seed=args.seed)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            pairwise.append(compare_two(names[i], data[names[i]], names[j], data[names[j]],
                                        paired=args.paired))
    if args.paired:
        out["paired_analysis"] = apply_holm_bonferroni(pairwise, alpha=args.alpha)
    else:
        out["paired_analysis"] = {"enabled": False}

    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
