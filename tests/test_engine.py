import numpy as np
import pytest

from unhinged.filters import build_pair_data
from unhinged.metrics import gini, summarise
from unhinged.population import MALE, generate_population
from unhinged.predictor import LikeModel, auc
from unhinged.simulation import FOUND_SOMEONE, GroundTruth, SimConfig, run_simulation
from unhinged.strategies import ALL_STRATEGIES, harmonic_mean


@pytest.fixture(scope="module")
def city():
    pop = generate_population(400, seed=1)
    return pop, build_pair_data(pop)


def test_population_ratio_and_ages(city):
    pop, _ = city
    assert 0.65 < (pop.gender == MALE).mean() < 0.85
    assert pop.age.min() >= 21
    assert (pop.age_min <= pop.age_max).all()


def test_eligibility_is_mutual_and_respects_filters(city):
    pop, pairs = city
    e = pairs.eligible
    assert (e == e.T).all()
    assert not e.diagonal().any()
    v, c = np.nonzero(e)
    assert (pop.gender[c] == pop.seeks[v]).all()
    assert ((pop.age[c] >= pop.age_min[v]) & (pop.age[c] <= pop.age_max[v])).all()
    assert (pairs.km[v, c] <= pop.max_km[v]).all()
    # A hard dealbreaker on intent is never violated.
    hard = pop.hard_intent[v]
    assert pop.accept_intent[v[hard], pop.intent[c[hard]]].all()


def test_harmonic_mean_penalises_one_sided_interest():
    assert harmonic_mean(np.array(0.9), np.array(0.1)) < harmonic_mean(np.array(0.5), np.array(0.5))


def test_gini_bounds():
    assert gini(np.ones(10)) == pytest.approx(0.0)
    assert gini(np.array([0] * 9 + [1])) == pytest.approx(0.9)


def test_auc_and_like_model_learn_a_clear_signal():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(4000, 6))
    y = rng.random(4000) < 1 / (1 + np.exp(-(2 * X[:, 0] - X[:, 3])))
    model = LikeModel().fit(X, y)
    assert auc(y, model.predict_rows(X)) > 0.75
    assert auc(np.array([0, 1]), np.array([0.2, 0.8])) == 1.0


def test_ground_truth_is_calibrated(city):
    pop, pairs = city
    cfg = SimConfig()
    truth = GroundTruth(pop, pairs, cfg)
    p = 1 / (1 + np.exp(-truth.logit))
    men = pop.gender == MALE
    assert p[men][pairs.eligible[men]].mean() == pytest.approx(cfg.male_like_rate, abs=0.01)
    assert p[~men][pairs.eligible[~men]].mean() == pytest.approx(cfg.female_like_rate, abs=0.01)


@pytest.mark.parametrize("name", list(ALL_STRATEGIES))
def test_simulation_invariants(city, name):
    pop, pairs = city
    cfg = SimConfig(days=8, seed=3)
    truth = GroundTruth(pop, pairs, cfg)
    res = run_simulation(pop, pairs, truth, ALL_STRATEGIES[name](), cfg)

    pairs_matched = {(min(a, b), max(a, b)) for a, b, _ in res.matches}
    assert len(pairs_matched) == len(res.matches), "a pair matched twice"
    for a, b, _ in res.matches:
        assert a != b and pairs.eligible[a, b]
    assert len(res.dates) <= len(res.matches)
    # Everyone who left with someone did so because of a date that went well.
    couples = {u for a, b, _, ok in res.dates if ok for u in (a, b)}
    assert set(np.flatnonzero(res.left_reason == FOUND_SOMEONE)) == couples

    summary = summarise(res, pop)
    assert summary["couples_left_together"] == sum(1 for d in res.dates if d[3])


def test_simulation_is_reproducible(city):
    pop, pairs = city
    cfg = SimConfig(days=5, seed=9)
    truth = GroundTruth(pop, pairs, cfg)
    a = run_simulation(pop, pairs, truth, ALL_STRATEGIES["reciprocal_capacity"](), cfg)
    b = run_simulation(pop, pairs, truth, ALL_STRATEGIES["reciprocal_capacity"](), cfg)
    assert a.matches == b.matches and a.dates == b.dates


def test_fair_exposure_boosts_starved_candidates_only_where_interest_is_mutual():
    from unhinged.predictor import UserStats
    from unhinged.strategies import FairExposureStrategy, RankContext

    p_hat = np.array([[0.0, 0.6, 0.6], [0.6, 0.0, 0.1], [0.6, 0.1, 0.0]], dtype=np.float32)
    ctx = RankContext(
        p_hat=p_hat,
        stats=UserStats.empty(3),
        pending=np.zeros(3, dtype=np.int32),
        review_cap=5,
        rng=np.random.default_rng(0),
        starvation=np.array([0.0, 0.0, 1.0], dtype=np.float32),  # user 2 is starved
    )
    s = FairExposureStrategy().scores(ctx)
    assert s[0, 2] > s[0, 1]  # same mutual interest, starved candidate ranks higher
    assert s[0, 2] == pytest.approx(2 * s[0, 1])
