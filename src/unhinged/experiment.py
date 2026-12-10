"""Compare ranking strategies on the same simulated cities.

    python -m unhinged.experiment --users 4000 --days 30 --seeds 0 1 2 3 4 5 6 7 8 9 --jobs 2

Every strategy runs on the same city for each seed, so differences between
strategies are compared seed by seed (paired), which cuts noise a lot.
"""

from __future__ import annotations

import argparse
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from .filters import build_pair_data
from .metrics import METRIC_LABELS, summarise, to_markdown
from .population import generate_population
from .simulation import GroundTruth, SimConfig, run_simulation
from .strategies import ALL_STRATEGIES

HEADLINE_METRICS = ("couples_left_together", "pct_gave_up", "matches_per_100_likes", "likes_expired_unseen")

# Two-sided 95% t critical values by degrees of freedom.
_T95 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262,
        10: 2.228, 12: 2.179, 15: 2.131, 20: 2.086, 30: 2.042}


def t95(df: int) -> float:
    if df < 1:
        return float("nan")
    eligible = [d for d in _T95 if d <= df]
    return _T95[max(eligible)] if df <= 30 else 1.96


def mean_ci(values: list[float]) -> tuple[float, float]:
    """Mean and half-width of its 95% confidence interval."""
    x = np.asarray(values, dtype=np.float64)
    x = x[~np.isnan(x)]
    if x.size == 0:
        return float("nan"), float("nan")
    if x.size == 1:
        return float(x[0]), float("nan")
    return float(x.mean()), float(t95(x.size - 1) * x.std(ddof=1) / np.sqrt(x.size))


def run_seed(users: int, days: int, seed: int, strategies: list[str]) -> dict[str, dict[str, float]]:
    pop = generate_population(users, seed=seed)
    pairs = build_pair_data(pop)
    cfg = SimConfig(days=days, seed=seed)
    truth = GroundTruth(pop, pairs, cfg)
    out = {}
    t0 = time.time()
    for name in strategies:
        out[name] = summarise(run_simulation(pop, pairs, truth, ALL_STRATEGIES[name](), cfg), pop)
    print(f"seed {seed} done in {time.time() - t0:.0f}s", flush=True)
    return out


def run(users: int, days: int, seeds: list[int], strategies: list[str], jobs: int = 1) -> dict[str, list[dict]]:
    """Returns strategy -> list of per-seed summaries, in seed order."""
    if jobs > 1:
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            results = list(pool.map(run_seed, [users] * len(seeds), [days] * len(seeds), seeds, [strategies] * len(seeds)))
    else:
        results = [run_seed(users, days, s, strategies) for s in seeds]
    return {name: [r[name] for r in results] for name in strategies}


def averages(per_seed: dict[str, list[dict]]) -> dict[str, dict[str, float]]:
    return {
        name: {key: mean_ci([r[key] for r in runs])[0] for key in runs[0]}
        for name, runs in per_seed.items()
    }


def paired_differences(per_seed: dict[str, list[dict]], baseline: str, metric: str) -> dict[str, tuple[float, float]]:
    """Mean and 95% CI of (strategy - baseline) on one metric, paired by seed."""
    base = [r[metric] for r in per_seed[baseline]]
    return {
        name: mean_ci([r[metric] - b for r, b in zip(runs, base)])
        for name, runs in per_seed.items()
        if name != baseline
    }


def _fmt(mean: float, half: float, decimals: int) -> str:
    if np.isnan(half):
        return f"{mean:,.{decimals}f}"
    return f"{mean:,.{decimals}f} ± {half:,.{decimals}f}"


def report(per_seed: dict[str, list[dict]], baseline: str) -> str:
    n_seeds = len(next(iter(per_seed.values())))
    names = list(per_seed)
    parts = [f"Averages over {n_seeds} seed(s):", "", to_markdown(averages(per_seed)), ""]

    parts += [f"Headline metrics, mean ± 95% CI over seeds:", ""]
    parts.append("| Metric | " + " | ".join(names) + " |")
    parts.append("|---|" + "---|" * len(names))
    for metric in HEADLINE_METRICS:
        dec = 1 if metric.startswith(("pct_", "matches_per")) else 0
        cells = [_fmt(*mean_ci([r[metric] for r in per_seed[n]]), dec) for n in names]
        parts.append(f"| {METRIC_LABELS[metric]} | " + " | ".join(cells) + " |")
    parts.append("")

    if baseline in per_seed and n_seeds > 1:
        others = [n for n in names if n != baseline]
        parts += [f"Difference vs `{baseline}`, paired by seed (mean ± 95% CI; a CI that excludes 0 is a real difference):", ""]
        parts.append("| Metric | " + " | ".join(others) + " |")
        parts.append("|---|" + "---|" * len(others))
        for metric in HEADLINE_METRICS:
            dec = 1 if metric.startswith(("pct_", "matches_per")) else 0
            diffs = paired_differences(per_seed, baseline, metric)
            cells = [_fmt(*diffs[n], dec) for n in others]
            parts.append(f"| {METRIC_LABELS[metric]} | " + " | ".join(cells) + " |")
    return "\n".join(parts)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--users", type=int, default=2000)
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--seeds", type=int, nargs="+", default=[0])
    ap.add_argument("--strategies", nargs="+", default=list(ALL_STRATEGIES), choices=list(ALL_STRATEGIES))
    ap.add_argument("--baseline", default="random", help="strategy to compare the others against")
    ap.add_argument("--jobs", type=int, default=1, help="seeds to run in parallel")
    ap.add_argument("--out", help="also write the report to this markdown file")
    args = ap.parse_args()

    per_seed = run(args.users, args.days, args.seeds, args.strategies, jobs=args.jobs)
    text = report(per_seed, args.baseline)
    print()
    print(text)
    if args.out:
        with open(args.out, "w") as fh:
            fh.write(text + "\n")


if __name__ == "__main__":
    main()
