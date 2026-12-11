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


def _synthetic_events(pop, label_fn, n_events=40000, seed=5):
    """Random (viewer, target) events with labels from label_fn, split 75/25 in time."""
    from unhinged.predictor import UserStats

    rng = np.random.default_rng(seed)
    n = pop.size
    v = rng.integers(0, n, n_events)
    t = rng.integers(0, n, n_events)
    keep = v != t
    v, t = v[keep], t[keep]
    y = label_fn(rng, v, t)
    cut = int(0.75 * v.size)
    stats = UserStats.empty(n)  # counts only the training events, like a real fit time
    np.add.at(stats.sent_views, v[:cut], 1)
    np.add.at(stats.recv_views, t[:cut], 1)
    np.add.at(stats.sent_likes, v[:cut], y[:cut])
    np.add.at(stats.recv_likes, t[:cut], y[:cut])
    return v, t, y, cut, stats


def _log_loss(y, p):
    p = np.clip(p, 1e-7, 1 - 1e-7)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def test_taste_model_learns_hidden_low_rank_taste(city):
    from unhinged.predictor import LikeModel, TasteModel

    pop, pairs = city
    hidden = np.random.default_rng(6)
    taste, traits = hidden.normal(size=(pop.size, 3)), hidden.normal(size=(pop.size, 3))

    def labels(rng, v, t):
        return rng.random(v.size) < 1 / (1 + np.exp(-1.5 * np.einsum("ij,ij->i", taste[v], traits[t])))

    v, t, y, cut, stats = _synthetic_events(pop, labels)
    tr, te = slice(0, cut), slice(cut, None)
    plain = LikeModel().fit_events(v[tr], t[tr], y[tr], stats, pairs)
    tm = TasteModel(n_users=pop.size, seed=0).fit_events(v[tr], t[tr], y[tr], stats, pairs)
    auc_plain = auc(y[te], plain.score_new_events(v[te], t[te], pairs))
    auc_taste = auc(y[te], tm.score_new_events(v[te], t[te], pairs))
    assert auc_taste > auc_plain + 0.1
    m = tm.predict_matrix(stats, pairs)
    assert m.shape == (pop.size, pop.size) and m.dtype == np.float32
    # The full matrix agrees with per-event scoring
    assert np.allclose(m[v[te][:200], t[te][:200]], tm.predict_events(v[te][:200], t[te][:200], stats, pairs), atol=1e-3)


def test_taste_model_does_not_overfit_noise_even_after_retrains(city):
    from unhinged.predictor import LikeModel, TasteModel

    pop, pairs = city
    v, t, y, cut, stats = _synthetic_events(pop, lambda rng, v, t: rng.random(v.size) < 0.3)
    tr, te = slice(0, cut), slice(cut, None)
    plain = LikeModel().fit_events(v[tr], t[tr], y[tr], stats, pairs)
    tm = TasteModel(n_users=pop.size, seed=0)
    losses = []
    for _ in range(4):  # warm-started retrains on the same data
        tm.fit_events(v[tr], t[tr], y[tr], stats, pairs)
        losses.append(_log_loss(y[te], tm.score_new_events(v[te], t[te], pairs)))
    plain_loss = _log_loss(y[te], plain.score_new_events(v[te], t[te], pairs))
    assert losses[0] <= plain_loss + 0.005
    assert max(losses) <= losses[0] + 0.005


def test_taste_model_shrinks_cold_users_more_than_busy_ones(city):
    from unhinged.predictor import TasteModel

    pop, pairs = city
    rng0 = np.random.default_rng(1)
    weights = rng0.pareto(1.0, pop.size) + 0.01  # very uneven activity
    taste, traits = rng0.normal(size=(pop.size, 3)), rng0.normal(size=(pop.size, 3))

    def labels(rng, v, t):  # real taste signal, so busy users have something to learn
        return rng.random(v.size) < 1 / (1 + np.exp(-1.5 * np.einsum("ij,ij->i", taste[v], traits[t])))

    rng = np.random.default_rng(2)
    p = weights / weights.sum()
    v = rng.choice(pop.size, 30000, p=p)
    t = rng.integers(0, pop.size, 30000)
    keep = v != t
    v, t = v[keep], t[keep]
    y = labels(rng, v, t)
    from unhinged.predictor import UserStats

    stats = UserStats.empty(pop.size)
    np.add.at(stats.sent_views, v, 1)
    np.add.at(stats.recv_views, t, 1)
    np.add.at(stats.sent_likes, v, y)
    np.add.at(stats.recv_likes, t, y)
    tm = TasteModel(n_users=pop.size, seed=0).fit_events(v, t, y, stats, pairs)
    counts = np.bincount(v, minlength=pop.size)
    norms = np.linalg.norm(tm.taste, axis=1)
    cold, busy = norms[(counts > 0) & (counts <= 2)], norms[counts >= 50]
    assert cold.size and busy.size
    assert cold.mean() < busy.mean()
    # Cold users are pulled below their starting size (init norm about 0.1 * sqrt(8) = 0.28).
    assert cold.mean() < 0.2


def test_make_like_model_rejects_unknown_kind():
    from unhinged.predictor import make_like_model

    with pytest.raises(ValueError):
        make_like_model("magic", n_users=3)


def test_taste_model_in_simulation_is_not_worse_than_logistic(city):
    pop, pairs = city
    aucs = {}
    for kind in ("logistic", "taste"):
        cfg = SimConfig(days=14, seed=2, like_model=kind)
        res = run_simulation(pop, pairs, GroundTruth(pop, pairs, cfg), ALL_STRATEGIES["reciprocal_capacity"](), cfg)
        assert len(res.matches) > 0
        aucs[kind] = res.model_auc
    assert np.isfinite(aucs["taste"]) and aucs["taste"] > 0.5
    assert aucs["taste"] >= aucs["logistic"] - 0.03


def test_strategies_without_a_model_report_no_auc(city):
    pop, pairs = city
    cfg = SimConfig(days=10, seed=2)
    res = run_simulation(pop, pairs, GroundTruth(pop, pairs, cfg), ALL_STRATEGIES["random"](), cfg)
    assert np.isnan(res.model_auc)


def test_taste_model_handles_tiny_event_logs(city):
    from unhinged.predictor import TasteModel, UserStats

    pop, pairs = city
    v, t, y = np.array([0, 1, 2]), np.array([3, 4, 5]), np.array([True, False, True])
    stats = UserStats.empty(pop.size)
    np.add.at(stats.sent_views, v, 1)
    np.add.at(stats.recv_views, t, 1)
    tm = TasteModel(n_users=pop.size, seed=0).fit_events(v, t, y, stats, pairs)
    assert np.isfinite(tm.w).all() and np.isfinite(tm.b)
    assert np.isfinite(tm.score_new_events(v, t, pairs)).all()


def test_apply_reservations_inserts_reserved_candidate():
    from unhinged.simulation import apply_reservations

    S = np.array([[-np.inf, 0.9, 0.8, 0.1, -np.inf], [0.5, -np.inf, 0.4, 0.3, 0.2]], dtype=np.float32)
    top = np.array([[1, 2], [0, 2]])
    inserted = apply_reservations(top, S, np.array([3, 4]))
    assert inserted == {(0, 3), (1, 4)}
    assert set(top[0]) == {1, 3}  # 3 replaced the lowest slot (2)
    assert set(top[1]) == {0, 4}
    # Already in the feed, or not allowed (-inf): nothing changes, nothing counted.
    top2 = np.array([[1, 2], [0, 2]])
    assert apply_reservations(top2, S, np.array([2, -1])) == set()
    assert apply_reservations(top2, S, np.array([0, -1])) == set()
    assert set(top2[0]) == {1, 2}


def test_apply_reservations_fills_an_empty_slot_first():
    from unhinged.simulation import apply_reservations

    S = np.array([[-np.inf, 0.9, -np.inf, 0.1]], dtype=np.float32)
    top = np.array([[1, 2]])  # slot 2 is -inf: fewer candidates than feed slots
    assert apply_reservations(top, S, np.array([3])) == {(0, 3)}
    assert set(top[0]) == {1, 3}


def _floor_case(pending=None, p_hat=None):
    p_hat = np.full((5, 5), 0.5, dtype=np.float32) if p_hat is None else p_hat
    ctx = _fair_ctx(p_hat, [0.0, 0.0, 0.0, 1.0, 0.5], pending=pending or [0] * 5)
    S = np.array(
        [
            [-np.inf, 0.1, 0.1, 0.9, 0.8],  # viewer 0 is the best match for both 3 and 4
            [0.1, -np.inf, 0.1, 0.2, 0.7],
            [0.1, 0.1, -np.inf, 0.3, 0.1],
            [-np.inf] * 5,
            [-np.inf] * 5,
        ],
        dtype=np.float32,
    )
    top = np.array([[1, 2], [0, 2], [0, 1], [0, 1], [0, 1]])
    return ctx, S, top


def test_intro_floor_gives_each_starved_user_one_distinct_best_viewer():
    from unhinged.strategies import IntroFloorStrategy

    ctx, S, top = _floor_case()
    out = IntroFloorStrategy().reserve(ctx, S, top)
    assert out[0] == 3  # most starved goes first and takes the best viewer
    assert out[1] == 4  # next best free viewer for user 4
    assert (out[2:] == -1).all()
    ctx_full, S, top = _floor_case(pending=[0, 0, 0, 5, 5])  # full queues get nothing
    assert (IntroFloorStrategy().reserve(ctx_full, S, top) == -1).all()


def test_intro_floor_skips_viewers_who_already_see_them_or_are_not_interested():
    from unhinged.strategies import IntroFloorStrategy

    ctx, S, top = _floor_case()
    top[0] = [3, 1]  # viewer 0 already has user 3 in the feed
    out = IntroFloorStrategy().reserve(ctx, S, top)
    assert out[0] == 4 and out[2] == 3 and out[1] == -1
    # Viewer 0 is less likely than usual (1/3) to like user 3: not picked for them.
    p_hat = np.full((5, 5), 0.5, dtype=np.float32)
    p_hat[0, 3] = 0.2
    ctx, S, top = _floor_case(p_hat=p_hat)
    out = IntroFloorStrategy().reserve(ctx, S, top)
    assert out[0] == 4 and out[2] == 3


def test_intro_floor_without_starved_users_equals_reciprocal_capacity(city):
    from unhinged.strategies import IntroFloorStrategy

    class NoFloor(IntroFloorStrategy):
        threshold = float("inf")

    pop, pairs = city
    cfg = SimConfig(days=10, seed=3)
    truth = GroundTruth(pop, pairs, cfg)
    a = run_simulation(pop, pairs, truth, NoFloor(), cfg)
    b = run_simulation(pop, pairs, truth, ALL_STRATEGIES["reciprocal_capacity"](), cfg)
    assert a.matches == b.matches and a.dates == b.dates


def test_intro_floor_reserves_intros_in_simulation(city):
    pop, pairs = city
    cfg = SimConfig(days=10, seed=3)
    res = run_simulation(pop, pairs, GroundTruth(pop, pairs, cfg), ALL_STRATEGIES["intro_floor"](), cfg)
    assert res.intros_reserved > 0
    assert res.intros_liked <= res.intros_shown <= res.intros_reserved


def test_select_feed_top_and_random_slots():
    from unhinged.simulation import select_feed

    rng = np.random.default_rng(0)
    S = rng.random((50, 50)).astype(np.float32)
    S[:, 40:] = -np.inf  # not allowed
    plain = select_feed(S, 5, 0, rng)
    assert all(set(plain[v]) == set(np.argsort(-S[v])[:5]) for v in range(50))
    mixed = select_feed(S, 5, 2, rng)
    for v in range(50):
        assert len(set(mixed[v])) == 5  # no duplicates
        assert set(np.argsort(-S[v])[:3]) <= set(mixed[v])  # the 3 best are kept
        assert np.isfinite(S[v, mixed[v]]).all()  # random picks are allowed candidates
    # Fewer allowed candidates than slots: the extra slots point at -inf and get skipped.
    tiny = np.full((2, 6), -np.inf, dtype=np.float32)
    tiny[0, 1] = 0.5
    feed = select_feed(tiny, 3, 2, rng)
    assert 1 in feed[0] and np.isfinite(tiny[0, feed[0]]).sum() == 1


def test_select_feed_without_explore_matches_plain_top_k_and_draws_nothing():
    from unhinged.simulation import select_feed

    S = np.random.default_rng(1).random((30, 30)).astype(np.float32)
    rng = np.random.default_rng(7)
    state = rng.bit_generator.state
    feed = select_feed(S, 5, 0, rng)
    assert np.array_equal(feed, np.argpartition(-S, kth=4, axis=1)[:, :5])
    assert rng.bit_generator.state == state


def test_select_feed_all_random_and_square_tiny_case():
    from unhinged.simulation import select_feed

    rng = np.random.default_rng(0)
    S = rng.random((10, 10)).astype(np.float32)
    feed = select_feed(S, 4, 4, rng)  # explore == k: every slot random
    assert feed.shape == (10, 4) and all(len(set(r)) == 4 for r in feed)
    tiny = np.full((4, 4), -np.inf, dtype=np.float32)
    tiny[0, 1] = 0.5
    feed = select_feed(tiny, 3, 2, rng)
    assert np.isfinite(tiny[0, feed[0]]).sum() == 1


def test_paced_busy_gives_recently_matched_viewers_a_random_capacity_aware_feed():
    from unhinged.strategies import PacedBusyStrategy, ReciprocalCapacityStrategy

    p_hat = np.full((3, 3), 0.5, dtype=np.float32)
    ctx = _fair_ctx(p_hat, [0.0, 0.0, 0.0], pending=[0, 0, 5])
    ctx.recent_matches = np.array([1, 0, 0])
    paced = PacedBusyStrategy().scores(ctx)
    plain = ReciprocalCapacityStrategy().scores(ctx)
    assert np.array_equal(paced[1:], plain[1:])
    assert not np.allclose(paced[0], plain[0])
    # Candidate 2's queue is full (capacity 0.5): a busy viewer's random score is discounted too.
    many = _fair_ctx(p_hat, [0.0] * 3, pending=[0, 0, 5])
    many.recent_matches = np.array([1, 1, 1])
    draws = np.stack([PacedBusyStrategy().scores(many) for _ in range(300)])
    assert draws[:, :, 2].max() <= 0.5 + 1e-6


def test_simulation_passes_recent_matches_to_strategies(city):
    from unhinged.strategies import RandomStrategy

    class Recorder(RandomStrategy):
        def __init__(self):
            self.recent = []

        def scores(self, ctx):
            self.recent.append(None if ctx.recent_matches is None else ctx.recent_matches.copy())
            return super().scores(ctx)

    pop, pairs = city
    cfg = SimConfig(days=6, seed=4)
    rec = Recorder()
    res = run_simulation(pop, pairs, GroundTruth(pop, pairs, cfg), rec, cfg)
    assert all(r is not None for r in rec.recent)
    a, b, d = res.matches[0]
    if d + 1 < cfg.days:
        assert rec.recent[d + 1][a] >= 1 and rec.recent[d + 1][b] >= 1


def test_paced_inbound_orders_busy_users_oldest_first():
    from unhinged.strategies import PacedInboundStrategy

    p_hat = np.array([[0.0, 0.1, 0.9, 0.5], [0.5] * 4, [0.5] * 4, [0.5] * 4], dtype=np.float32)
    ctx = _fair_ctx(p_hat, [0.0] * 4)
    likers = [1, 2, 3]  # oldest first
    ctx.recent_matches = np.array([1, 0, 0, 0])
    assert PacedInboundStrategy().order_inbound(0, likers, ctx) == [1, 2, 3]
    ctx.recent_matches = np.array([0, 0, 0, 0])
    assert PacedInboundStrategy().order_inbound(0, likers, ctx) == [2, 3, 1]  # best first
    ctx.recent_matches = None
    assert PacedInboundStrategy().order_inbound(0, likers, ctx) == [2, 3, 1]  # no info: best first


def test_inbound_queue_reaches_strategies_oldest_first_and_busy_is_live(city):
    from unhinged.strategies import PacedInboundStrategy

    class Recorder(PacedInboundStrategy):
        def __init__(self):
            self.day = -1
            self.first_seen = {}
            self.orders = []
            self.busy_snapshots = []

        def scores(self, ctx):
            self.day += 1
            return super().scores(ctx)

        def order_inbound(self, user, likers, ctx):
            for l in likers:
                self.first_seen.setdefault((user, l), self.day)
            self.orders.append([self.first_seen[(user, l)] for l in likers])
            self.busy_snapshots.append((self.day, user, int(ctx.recent_matches[user])))
            return super().order_inbound(user, likers, ctx)

    pop, pairs = city
    cfg = SimConfig(days=10, seed=6)
    rec = Recorder()
    res = run_simulation(pop, pairs, GroundTruth(pop, pairs, cfg), rec, cfg)
    assert rec.orders
    # Every queue handed to the strategy is in arrival order.
    assert all(o == sorted(o) for o in rec.orders)
    # A user who matched in today's feed counts as busy when reviewing later that day.
    feed_matches = {(a, d) for a, b, d in res.matches} | {(b, d) for a, b, d in res.matches}
    checked = [busy for day, u, busy in rec.busy_snapshots if (u, day) in feed_matches]
    assert checked and all(b >= 1 for b in checked)


def _crowded(n=60, k=3, hot=4, seed=0):
    """Everyone's top picks are the same few 'hot' candidates."""
    rng = np.random.default_rng(seed)
    S = rng.random((n, n)).astype(np.float32)
    S[:, :hot] += 2.0
    np.fill_diagonal(S, -np.inf)
    top = np.argpartition(-S, kth=k - 1, axis=1)[:, :k]
    return S, top


def test_exposure_budget_always_holds_and_keeps_highest_priority_viewers():
    from unhinged.simulation import apply_exposure_budget

    S, top = _crowded()
    out = apply_exposure_budget(S, top, horizon_days=10)
    budget = np.ceil(np.isfinite(S).sum(axis=0) / 10)
    shown = np.take_along_axis(S, out, axis=1)
    cols = out[np.isfinite(shown)]
    assert (np.bincount(cols, minlength=S.shape[0]) <= budget).all()
    holders = np.flatnonzero((out == 0).any(axis=1))
    assert set(holders) == set(np.argsort(-S[:, 0])[: int(budget[0])])
    # A custom priority decides who keeps a candidate instead of the score.
    prio = S.copy()
    prio[:10] += 10.0
    out2 = apply_exposure_budget(S, top, horizon_days=10, priority=prio)
    holders2 = np.flatnonzero((out2 == 0).any(axis=1))
    assert set(holders2) <= set(range(10))


def test_exposure_budget_only_touches_dropped_slots_and_leaves_s_alone():
    from unhinged.simulation import apply_exposure_budget

    S, top = _crowded()
    S_before = S.copy()
    out = apply_exposure_budget(S, top, horizon_days=10)
    assert np.array_equal(S, S_before)
    kept = out == top
    # Every changed slot replaced a hot candidate that was over budget.
    assert (top[~kept] < 4).all()
    # No duplicates, and every filled slot is an allowed profile.
    for v, row in enumerate(out):
        real = [c for c in row if c != v]
        assert len(set(real)) == len(real)
        assert np.isfinite(S[v, real]).all()


def test_exposure_budget_leaves_slot_empty_when_nothing_else_is_allowed():
    from unhinged.simulation import apply_exposure_budget

    n = 6
    S = np.full((n, n), -np.inf, dtype=np.float32)
    S[1:, 0] = 1.0  # everyone can only see candidate 0
    top = np.zeros((n, 1), dtype=np.int64)
    top[0, 0] = 1  # row 0 has nothing allowed; points at a -inf index
    out = apply_exposure_budget(S, top, horizon_days=5)  # budget ceil(5/5) = 1
    holders = [v for v in range(n) if out[v, 0] == 0]
    assert len(holders) == 1
    for v in range(1, n):
        if v not in holders:
            assert out[v, 0] == v and not np.isfinite(S[v, out[v, 0]])


def test_exposure_budget_rejects_unsafe_matrices():
    from unhinged.simulation import apply_exposure_budget

    with pytest.raises(ValueError):
        apply_exposure_budget(np.ones((3, 3), dtype=np.float32), np.zeros((3, 1), dtype=np.int64), 5)


def test_paced_busy_priority_puts_busy_viewers_last():
    from unhinged.strategies import PacedBusyStrategy

    p_hat = np.full((3, 3), 0.5, dtype=np.float32)
    ctx = _fair_ctx(p_hat, [0.0] * 3)
    ctx.recent_matches = np.array([1, 0, 0])
    S = np.array([[-np.inf, 0.9, 0.9], [0.05, -np.inf, 0.05], [0.05, 0.05, -np.inf]], dtype=np.float32)
    prio = PacedBusyStrategy().exposure_priority(ctx, S)
    assert prio[0, 1] < prio[2, 1]  # busy viewer 0's high random score ranks below dry viewer 2


def test_budget_changes_simulation_and_reports_feed_sizes(city):
    pop, pairs = city
    cfg = SimConfig(days=8, seed=5)
    truth = GroundTruth(pop, pairs, cfg)

    class NoBudget(ALL_STRATEGIES["paced_pool"]):
        exposure_horizon = None

    a = run_simulation(pop, pairs, truth, NoBudget(), cfg)
    b = run_simulation(pop, pairs, truth, ALL_STRATEGIES["paced_inbound"](), cfg)
    assert a.matches == b.matches and a.dates == b.dates
    c = run_simulation(pop, pairs, truth, ALL_STRATEGIES["paced_pool"](), cfg)
    assert c.matches != b.matches
    sb, sc = summarise(b, pop), summarise(c, pop)
    assert 0 < sc["feed_views_per_day_men"] <= sb["feed_views_per_day_men"] + 1e-9


def test_budget_with_explore_is_rejected(city):
    class Both(ALL_STRATEGIES["paced_pool"]):
        explore = 1

    pop, pairs = city
    cfg = SimConfig(days=2, seed=0)
    with pytest.raises(ValueError):
        run_simulation(pop, pairs, GroundTruth(pop, pairs, cfg), Both(), cfg)


def test_exposure_budget_fills_every_slot_that_has_a_candidate_with_budget_left():
    from unhinged.simulation import apply_exposure_budget

    S, top = _crowded(n=80, k=4, hot=6)
    out = apply_exposure_budget(S, top, horizon_days=8)
    budget = np.ceil(np.isfinite(S).sum(axis=0) / 8)
    shown = np.isfinite(np.take_along_axis(S, out, axis=1))
    counts = np.bincount(out[shown], minlength=S.shape[0])
    assert (counts <= budget).all()
    # No empty slot while some allowed candidate not in that feed still has room.
    spare = counts < budget
    for v in range(S.shape[0]):
        if (~shown[v]).any():
            options = np.isfinite(S[v]) & spare
            options[out[v]] = False
            assert not options.any(), v
    # With random rounding the budget can only be lower, never higher.
    out_r = apply_exposure_budget(S, top, horizon_days=8, rng=np.random.default_rng(3))
    shown_r = np.isfinite(np.take_along_axis(S, out_r, axis=1))
    assert (np.bincount(out_r[shown_r], minlength=S.shape[0]) <= budget).all()


def test_exposure_budget_random_rounding_can_give_zero():
    from unhinged.simulation import apply_exposure_budget

    n = 30
    S = np.full((n, n), -np.inf, dtype=np.float32)
    S[1:4, 0] = 1.0  # candidate 0: 3 possible viewers, horizon 10 -> expected 0.3 a day
    np.fill_diagonal(S, -np.inf)
    top = np.zeros((n, 1), dtype=np.int64)
    top[0, 0] = 1
    shown_days = 0
    for day in range(400):
        out = apply_exposure_budget(S, top, horizon_days=10, rng=np.random.default_rng([0, day]))
        shown_days += int(((out == 0) & np.isfinite(np.take_along_axis(S, out, axis=1))).sum())
    assert 0.2 < shown_days / 400 < 0.4  # about 0.3 views a day on average


def test_paced_busy_priority_without_recent_info_is_plain_scores():
    from unhinged.strategies import PacedBusyStrategy

    ctx = _fair_ctx(np.full((3, 3), 0.5, dtype=np.float32), [0.0] * 3)
    ctx.recent_matches = None
    assert PacedBusyStrategy().exposure_priority(ctx, np.zeros((3, 3), dtype=np.float32)) is None
    ctx.recent_matches = np.array([1, 0, 0])
    S = np.array([[-np.inf, 5.0, 5.0], [0.0, -np.inf, 0.0], [0.0, 0.0, -np.inf]], dtype=np.float32)
    prio = PacedBusyStrategy().exposure_priority(ctx, S)  # scores outside [0, 1] still order correctly
    assert prio[0, 1] < prio[2, 1]


def test_budget_holds_inside_the_simulation(city, monkeypatch):
    import unhinged.simulation as sim

    original = sim.apply_exposure_budget
    violations = []

    def spy(S, top, horizon_days, priority=None, rng=None):
        out = original(S, top, horizon_days, priority=priority, rng=rng)
        remaining = np.isfinite(S).sum(axis=0) / horizon_days
        shown = np.isfinite(np.take_along_axis(S, out, axis=1))
        counts = np.bincount(out[shown], minlength=S.shape[0])
        violations.append(int((counts > np.ceil(remaining)).sum()))
        return out

    monkeypatch.setattr(sim, "apply_exposure_budget", spy)
    pop, pairs = city
    cfg = SimConfig(days=10, seed=2)
    res = sim.run_simulation(pop, pairs, GroundTruth(pop, pairs, cfg), ALL_STRATEGIES["paced_pool"](), cfg)
    assert violations and sum(violations) == 0
    assert (res.empty_feed_days >= 0).all() and res.empty_feed_days.sum() > 0
