"""Compare ranking strategies on the same simulated cities.

    python -m unhinged.experiment --users 4000 --days 30 --seeds 0 1 2 3 4 5 6 7 8 9 --jobs 2

Every strategy runs on the same city with the same random draws for each
seed, so differences between strategies are compared seed by seed (paired),
which cuts noise a lot.
"""

from __future__ import annotations

import argparse
import json
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from .filters import build_pair_data
from .metrics import METRIC_LABELS, summarise, to_markdown
from .population import generate_population
from .predictor import LIKE_MODELS
from .simulation import GroundTruth, SimConfig, run_simulation
from .strategies import ALL_STRATEGIES

HEADLINE_METRICS = ("couples_left_together", "pct_gave_up", "matches_per_100_likes", "likes_expired_unseen")

# Two-sided 95% t critical values by degrees of freedom. Lookups for a df
# between table entries use the next smaller df, which gives a slightly
# larger value, so intervals are never too narrow.
_T95 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262,
        10: 2.228, 12: 2.179, 15: 2.131, 20: 2.086, 30: 2.042, 40: 2.021, 60: 2.000, 120: 1.980}


def t95(df: int) -> float:
    if df < 1:
        return float("nan")
    return _T95[max(d for d in _T95 if d <= df)]


def mean_ci(values: list[float]) -> tuple[float, float]:
    """Mean and half-width of its 95% confidence interval, ignoring NaNs."""
    x = np.asarray(values, dtype=np.float64)
    x = x[~np.isnan(x)]
    if x.size == 0:
        return float("nan"), float("nan")
    if x.size == 1:
        return float(x[0]), float("nan")
    return float(x.mean()), float(t95(x.size - 1) * x.std(ddof=1) / np.sqrt(x.size))


def run_seed(
    users: int, days: int, seed: int, strategies: list[str], like_model: str = "logistic"
) -> dict[str, dict[str, float]]:
    t0 = time.time()
    pop = generate_population(users, seed=seed)
    pairs = build_pair_data(pop)
    cfg = SimConfig(days=days, seed=seed, like_model=like_model)
    truth = GroundTruth(pop, pairs, cfg)
    setup = time.time() - t0
    out = {}
    for name in strategies:
        out[name] = summarise(run_simulation(pop, pairs, truth, ALL_STRATEGIES[name](), cfg), pop)
    median_elig = int(np.median(pairs.eligible.sum(axis=1)))
    print(
        f"seed {seed}: median eligible partners {median_elig}, setup {setup:.0f}s, total {time.time() - t0:.0f}s",
        flush=True,
    )
    return out


def run(
    users: int, days: int, seeds: list[int], strategies: list[str], jobs: int = 1, like_model: str = "logistic"
) -> dict[str, list[dict]]:
    """Returns strategy -> list of per-seed summaries, in seed order.

    Each parallel job holds several N x N matrices: about 1 GB at 4,000 users,
    growing with the square of the user count.
    """
    if len(set(seeds)) != len(seeds):
        raise ValueError("seeds must be unique; a repeated seed is the same city and would fake certainty")
    workers = min(jobs, len(seeds))
    if workers > 1:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            futures = [pool.submit(run_seed, users, days, s, strategies, like_model) for s in seeds]
            results = [f.result() for f in futures]  # in seed order
    else:
        results = [run_seed(users, days, s, strategies, like_model) for s in seeds]
    return {name: [r[name] for r in results] for name in strategies}


def averages(per_seed: dict[str, list[dict]]) -> dict[str, dict[str, float]]:
    return {
        name: {key: mean_ci([r[key] for r in runs])[0] for key in runs[0]}
        for name, runs in per_seed.items()
    }


def paired_differences(per_seed: dict[str, list[dict]], baseline: str, metric: str) -> dict[str, tuple[float, float]]:
    """Mean and 95% CI of (strategy - baseline) on one metric, paired by seed.

    A NaN on either side drops that seed's pair.
    """
    base = [r[metric] for r in per_seed[baseline]]
    return {
        name: mean_ci([r[metric] - b for r, b in zip(runs, base)])
        for name, runs in per_seed.items()
        if name != baseline
    }


def _fmt(mean: float, half: float, decimals: int) -> str:
    if np.isnan(mean):
        return "n/a"
    if np.isnan(half):
        return f"{mean:,.{decimals}f}"
    return f"{mean:,.{decimals}f} ± {half:,.{decimals}f}"


def _decimals(metric: str) -> int:
    return 1 if metric.startswith(("pct_", "matches_per")) else 0


def report(per_seed: dict[str, list[dict]], baseline: str, like_model: str = "logistic") -> str:
    n_seeds = len(next(iter(per_seed.values())))
    names = list(per_seed)
    parts = [
        f"Like model: `{like_model}`. Averages over {n_seeds} seed(s):",
        "",
        to_markdown(averages(per_seed)),
        "",
    ]

    if n_seeds < 2:
        parts.append("Only 1 seed, so no confidence intervals or paired differences (need 2+).")
        return "\n".join(parts)

    parts += ["Headline metrics, mean ± 95% CI over seeds:", ""]
    parts.append("| Metric | " + " | ".join(names) + " |")
    parts.append("|---|" + "---|" * len(names))
    for metric in HEADLINE_METRICS:
        cells = [_fmt(*mean_ci([r[metric] for r in per_seed[n]]), _decimals(metric)) for n in names]
        parts.append(f"| {METRIC_LABELS[metric]} | " + " | ".join(cells) + " |")
    parts.append("")

    others = [n for n in names if n != baseline]
    if baseline not in per_seed:
        parts.append(f"No paired differences: baseline `{baseline}` was not among the strategies run.")
    elif others:
        parts += [
            f"Difference vs `{baseline}`, paired by seed (mean ± 95% CI). A CI that excludes 0 suggests a real "
            "difference; with this many comparisons, expect about 1 in 20 to do so by chance.",
            "",
        ]
        parts.append("| Metric | " + " | ".join(others) + " |")
        parts.append("|---|" + "---|" * len(others))
        for metric in HEADLINE_METRICS:
            diffs = paired_differences(per_seed, baseline, metric)
            cells = [_fmt(*diffs[n], _decimals(metric)) for n in others]
            parts.append(f"| {METRIC_LABELS[metric]} | " + " | ".join(cells) + " |")
    return "\n".join(parts)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--users", type=int, default=2000)
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--seeds", type=int, nargs="+", default=[0])
    ap.add_argument("--strategies", nargs="+", default=list(ALL_STRATEGIES), choices=list(ALL_STRATEGIES))
    ap.add_argument("--baseline", default="random", choices=list(ALL_STRATEGIES),
                    help="strategy to compare the others against (added to the run if missing)")
    ap.add_argument("--like-model", default="logistic", choices=sorted(LIKE_MODELS),
                    help="logistic, or taste to add learned per-user taste factors")
    ap.add_argument("--jobs", type=int, default=1, help="seeds to run in parallel (about 1 GB each at 4,000 users)")
    ap.add_argument("--out", help="also write the report to this markdown file")
    ap.add_argument("--save-json", help="also save raw per-seed results to this JSON file")
    args = ap.parse_args()

    if len(set(args.seeds)) != len(args.seeds):
        ap.error("--seeds must be unique")
    strategies = list(args.strategies)
    if args.baseline not in strategies:
        strategies.insert(0, args.baseline)

    per_seed = run(args.users, args.days, args.seeds, strategies, jobs=args.jobs, like_model=args.like_model)
    text = report(per_seed, args.baseline, like_model=args.like_model)
    print()
    print(text)
    if args.out:
        with open(args.out, "w") as fh:
            fh.write(text + "\n")
    if args.save_json:
        with open(args.save_json, "w") as fh:
            json.dump({"args": vars(args), "seeds": args.seeds, "per_seed": per_seed}, fh, indent=1)


if __name__ == "__main__":
    main()
