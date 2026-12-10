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


def _fair_ctx(p_hat, starvation, pending=None):
    from unhinged.predictor import UserStats
    from unhinged.strategies import RankContext

    p_hat = np.asarray(p_hat, dtype=np.float32)
    n = p_hat.shape[0]
    return RankContext(
        p_hat=p_hat,
        stats=UserStats.empty(n),  # like rate 1/3 for everyone
        pending=np.zeros(n, dtype=np.int32) if pending is None else np.asarray(pending, dtype=np.int32),
        review_cap=5,
        rng=np.random.default_rng(0),
        starvation=np.asarray(starvation, dtype=np.float32),
    )


def test_fair_exposure_lifts_starved_candidate_the_viewer_is_into():
    from unhinged.strategies import FairExposureStrategy

    p_hat = [[0.0, 0.6, 0.6], [0.6, 0.0, 0.1], [0.6, 0.1, 0.0]]
    s = FairExposureStrategy().scores(_fair_ctx(p_hat, [0.0, 0.0, 1.0]))
    assert s[0, 2] > s[0, 1]
    assert s[0, 2] == pytest.approx(2 * s[0, 1], rel=0.01)


def test_fair_exposure_does_not_lift_where_viewer_is_not_interested():
    from unhinged.strategies import FairExposureStrategy

    # Candidate 1: unstarved, mutual 0.5. Candidate 2: starved, mutual about
    # 0.39, and viewer 0 is less likely than usual (0.25 < 1/3) to like them.
    # An ungated x2 boost would lift candidate 2 to about 0.78, above candidate 1.
    p_hat = [[0.0, 0.5, 0.25], [0.5, 0.0, 0.0], [0.9, 0.0, 0.0]]
    s = FairExposureStrategy().scores(_fair_ctx(p_hat, [0.0, 0.0, 1.0]))
    assert s[0, 2] < s[0, 1]


def test_fair_exposure_respects_full_queues():
    from unhinged.strategies import FairExposureStrategy, ReciprocalCapacityStrategy

    p_hat = [[0.0, 0.6, 0.6], [0.6, 0.0, 0.1], [0.6, 0.1, 0.0]]
    ctx = _fair_ctx(p_hat, [0.0, 0.0, 1.0], pending=[0, 0, 5])  # candidate 2's queue is full
    fair = FairExposureStrategy().scores(ctx)
    plain = ReciprocalCapacityStrategy().scores(ctx)
    assert fair[0, 2] == pytest.approx(plain[0, 2])
    # A nearly full queue: the starved candidate must not outrank an equally
    # good unstarved candidate with an empty queue.
    busy = _fair_ctx(p_hat, [0.0, 0.0, 1.0], pending=[0, 0, 4])
    s = FairExposureStrategy().scores(busy)
    assert s[0, 2] <= s[0, 1]


def test_starvation_counts_active_unmatched_days(city):
    from unhinged.strategies import RandomStrategy

    class Recorder(RandomStrategy):
        def __init__(self):
            self.starvation = []

        def scores(self, ctx):
            self.starvation.append(ctx.starvation.copy())
            return super().scores(ctx)

    pop, pairs = city
    cfg = SimConfig(days=8, seed=4)
    rec = Recorder()
    res = run_simulation(pop, pairs, GroundTruth(pop, pairs, cfg), rec, cfg)
    first_match = {}
    for a, b, d in res.matches:
        first_match.setdefault(a, d)
        first_match.setdefault(b, d)
    assert not rec.starvation[0].any()
    for d in range(cfg.days):
        for u in range(pop.size):
            left = res.left_day[u]
            if (left != -1 and left < d) or (u in first_match and first_match[u] < d):
                continue
            # Still active and never matched before day d: counts every day,
            # including users with nobody left to see.
            assert rec.starvation[d][u] == pytest.approx(min(d / cfg.giveup_after_days, 1.0)), (u, d)
    # A user who matched has a reset counter the next day.
    u, d = next((u, d) for u, d in first_match.items() if d + 1 < cfg.days and res.left_day[u] == -1)
    assert rec.starvation[d + 1][u] == pytest.approx(0.0)


def test_taste_model_learns_hidden_low_rank_taste(city):
    from unhinged.predictor import LikeModel, TasteModel, UserStats

    pop, pairs = city
    rng = np.random.default_rng(5)
    n = pop.size
    taste, traits = rng.normal(size=(n, 3)), rng.normal(size=(n, 3))
    v = rng.integers(0, n, 40000)
    t = rng.integers(0, n, 40000)
    keep = v != t
    v, t = v[keep], t[keep]
    y = rng.random(v.size) < 1 / (1 + np.exp(-1.5 * np.einsum("ij,ij->i", taste[v], traits[t])))
    stats = UserStats.empty(n)
    np.add.at(stats.sent_views, v, 1)
    np.add.at(stats.recv_views, t, 1)
    np.add.at(stats.sent_likes, v, y)
    np.add.at(stats.recv_likes, t, y)

    train, test = slice(0, 30000), slice(30000, None)
    plain = LikeModel().fit_events(v[train], t[train], y[train], stats, pairs)
    tm = TasteModel(n_users=n, epochs=200, seed=0).fit_events(v[train], t[train], y[train], stats, pairs)
    auc_plain = auc(y[test], plain.predict_events(v[test], t[test], y[test], stats, pairs))
    auc_taste = auc(y[test], tm.predict_events(v[test], t[test], y[test], stats, pairs))
    assert auc_taste > auc_plain + 0.1
    # The full matrix is well formed
    m = tm.predict_matrix(stats, pairs)
    assert m.shape == (n, n)
    assert 0 <= m.min() and m.max() <= 1


def test_make_like_model_rejects_unknown_kind():
    from unhinged.predictor import make_like_model

    with pytest.raises(ValueError):
        make_like_model("magic", n_users=3)


@pytest.mark.parametrize("name", ["reciprocal_capacity", "fair_exposure"])
def test_simulation_runs_with_taste_model(city, name):
    pop, pairs = city
    cfg = SimConfig(days=10, seed=2, like_model="taste")
    truth = GroundTruth(pop, pairs, cfg)
    res = run_simulation(pop, pairs, truth, ALL_STRATEGIES[name](), cfg)
    assert len(res.matches) > 0
