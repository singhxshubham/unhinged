"""Control experiment: shrink men's feeds at random (no budget) to match paced_pool.

Usage: python scripts/thin_men_control.py path/to/pool-results.json
The JSON must hold per-seed summaries for paced_inbound and pool25 (seeds 0-9).
"""
import sys, json, numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1] / "src"))
import unhinged.simulation as sim
from unhinged.population import generate_population, MALE
from unhinged.filters import build_pair_data
from unhinged.strategies import ALL_STRATEGIES
from unhinged.metrics import summarise

DROP = 0.45  # tuned so men lose about as many feed views a day as under pool25

def one(seed):
    pop = generate_population(4000, seed=seed); pairs = build_pair_data(pop); cfg = sim.SimConfig(days=30, seed=seed); truth = sim.GroundTruth(pop, pairs, cfg)
    men = pop.gender == MALE
    thin_rng = np.random.default_rng(10_000 + seed)
    def thin(S, top, horizon_days, priority=None, rng=None, max_rounds=50):
        top = top.copy()
        mask = men[:, None] & (thin_rng.random(top.shape) < DROP)
        rows = np.nonzero(mask)[0]
        top[mask] = rows  # own index: never allowed, so the slot is skipped
        return top
    sim.apply_exposure_budget = thin
    class Control(ALL_STRATEGIES["paced_inbound"]):
        name = "thin_men_control"
        exposure_horizon = 1  # just triggers the (patched) hook
    return summarise(sim.run_simulation(pop, pairs, truth, Control(), cfg), pop)

with ProcessPoolExecutor(2) as ex:
    res = list(ex.map(one, range(10)))
json.dump({"per_seed": {"thin_men_control": res}}, open("thin_men_control.json", "w"), indent=1)
d = json.load(open(sys.argv[1]))["per_seed"]
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1] / "src"))
from unhinged.experiment import mean_ci
for k in ("couples_left_together", "pct_gave_up", "pct_men_gave_up", "pct_women_gave_up", "feed_views_per_day_men", "matches_per_100_likes"):
    c = mean_ci([b[k]-a[k] for a, b in zip(d["paced_inbound"], res)])
    p = mean_ci([b[k]-a[k] for a, b in zip(d["paced_inbound"], d["pool25"])])
    print(f"{k:26} vs paced_inbound: control {c[0]:+6.2f} ± {c[1]:.2f}   pool25 {p[0]:+6.2f} ± {p[1]:.2f}")
