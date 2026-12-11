"""Ten-seed comparison of exposure-budget horizons 25 and 40 against paced_inbound and random."""
import sys, json, numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1] / "src"))
from unhinged.population import generate_population
from unhinged.filters import build_pair_data
from unhinged.simulation import GroundTruth, SimConfig, run_simulation
from unhinged.strategies import ALL_STRATEGIES, PacedPoolStrategy
from unhinged.metrics import summarise
def mk(h):
    return type(f"pool{h}", (PacedPoolStrategy,), {"exposure_horizon": h, "name": f"pool{h}"})
S = {"random": ALL_STRATEGIES["random"], "paced_inbound": ALL_STRATEGIES["paced_inbound"], "pool25": mk(25), "pool40": mk(40)}
def one(seed):
    pop = generate_population(4000, seed=seed); pairs = build_pair_data(pop); cfg = SimConfig(days=30, seed=seed); truth = GroundTruth(pop, pairs, cfg)
    return {name: summarise(run_simulation(pop, pairs, truth, cls(), cfg), pop) for name, cls in S.items()}
with ProcessPoolExecutor(2) as ex:
    res = list(ex.map(one, range(10)))
per_seed = {name: [r[name] for r in res] for name in S}
json.dump({"per_seed": per_seed}, open("pool_budget_horizons.json", "w"), indent=1)
print("done")
