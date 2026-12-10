"""Compare ranking strategies on the same simulated city.

    python -m unhinged.experiment --users 2000 --days 30 --seeds 0 1 2
"""

from __future__ import annotations

import argparse
import time

import numpy as np

from .filters import build_pair_data
from .metrics import summarise, to_markdown
from .population import generate_population
from .simulation import GroundTruth, SimConfig, run_simulation
from .strategies import ALL_STRATEGIES


def run(users: int, days: int, seeds: list[int], strategies: list[str], verbose: bool = True) -> dict:
    per_seed: dict[str, list[dict]] = {s: [] for s in strategies}
    for seed in seeds:
        pop = generate_population(users, seed=seed)
        pairs = build_pair_data(pop)
        cfg = SimConfig(days=days, seed=seed)
        truth = GroundTruth(pop, pairs, cfg)
        if verbose:
            elig = pairs.eligible.sum(axis=1)
            print(f"seed {seed}: {users} users, median eligible partners {int(np.median(elig))}")
        for name in strategies:
            t0 = time.time()
            res = run_simulation(pop, pairs, truth, ALL_STRATEGIES[name](), cfg)
            per_seed[name].append(summarise(res, pop))
            if verbose:
                print(f"  {name:<20} {time.time() - t0:5.1f}s")
    # Average each metric across seeds.
    return {
        name: {key: float(np.nanmean([r[key] for r in runs])) for key in runs[0]}
        for name, runs in per_seed.items()
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--users", type=int, default=2000)
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--seeds", type=int, nargs="+", default=[0])
    ap.add_argument("--strategies", nargs="+", default=list(ALL_STRATEGIES), choices=list(ALL_STRATEGIES))
    ap.add_argument("--out", help="also write the markdown table to this file")
    args = ap.parse_args()

    rows = run(args.users, args.days, args.seeds, args.strategies)
    table = to_markdown(rows)
    print()
    print(table)
    if args.out:
        with open(args.out, "w") as fh:
            fh.write(table + "\n")


if __name__ == "__main__":
    main()
