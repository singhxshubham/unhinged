"""Day-by-day market simulator.

Each simulated day:
1. Feed: every active user gets up to `feed_size` profiles chosen by the
   strategy, and likes or passes on each (ground truth decides).
2. Likes: a like goes into the other person's "Likes You" queue, unless they
   already liked back, which makes an instant match.
3. Review: every user reviews at most `inbound_review_cap` queued likes per
   day. Likes older than `like_expiry_days` expire unseen. This is where the
   3:1 gender ratio bites: women's queues overflow.
4. Matches can turn into a date; a date can go well, and then both people
   leave the app together (good churn).
5. Users who go `giveup_after_days` without a match may quit (bad churn).

Ground truth uses hidden attractiveness and taste. The strategies only get
what the like model learns from logged decisions.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .filters import PairData
from .population import MALE, Population
from .predictor import UserStats, auc, make_like_model, sigmoid
from .strategies import RankContext, Strategy

STILL_ACTIVE, FOUND_SOMEONE, GAVE_UP = 0, 1, 2


@dataclass
class SimConfig:
    days: int = 30
    feed_size: int = 5
    inbound_review_cap: int = 5
    like_expiry_days: int = 7
    warmup_days: int = 3
    retrain_every: int = 5
    fatigue_per_match: float = 0.15  # each match in the last 7 days lowers like odds
    giveup_after_days: int = 10
    giveup_prob: float = 0.08
    male_like_rate: float = 0.45  # share of shown profiles men like (Tinder-style data)
    female_like_rate: float = 0.15
    like_model: str = "logistic"  # or "taste" (adds learned per-user taste factors)
    seed: int = 0


class GroundTruth:
    """Hidden 'real world' behaviour, used only by the simulator."""

    def __init__(self, pop: Population, pairs: PairData, cfg: SimConfig):
        taste_fit = (pop.taste @ pop.traits.T).astype(np.float32)  # [viewer, candidate]
        core = (
            1.1 * pop.attractiveness[None, :].astype(np.float32)
            + 1.0 * taste_fit
            - 0.6 * pairs.soft_mismatch
            - 0.03 * pairs.km
            - 0.08 * pairs.age_gap
        ).astype(np.float32)
        base = np.zeros(pop.size, dtype=np.float32)
        for g, target in ((MALE, cfg.male_like_rate), (1 - MALE, cfg.female_like_rate)):
            rows = pop.gender == g
            base[rows] = _calibrate(core[rows][pairs.eligible[rows]], target)
        self.logit = core + base[:, None]
        # Chemistry on a date depends on taste both ways, not on looks.
        self.chemistry = 0.5 * (taste_fit + taste_fit.T)

    def like_prob(self, v: int, c: int, recent_matches: int, fatigue: float) -> float:
        return float(sigmoid(self.logit[v, c] - fatigue * recent_matches))


def _calibrate(core: np.ndarray, target: float) -> float:
    """Find the intercept that makes the mean like probability equal target."""
    if core.size == 0:
        return 0.0
    lo, hi = -20.0, 20.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if sigmoid(core + mid).mean() < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


@dataclass
class SimResult:
    strategy: str
    config: SimConfig
    matches: list[tuple[int, int, int]] = field(default_factory=list)  # (a, b, day)
    dates: list[tuple[int, int, int, bool]] = field(default_factory=list)  # (a, b, day, went_well)
    left_reason: np.ndarray | None = None
    left_day: np.ndarray | None = None
    stats: UserStats | None = None
    likes_sent: int = 0
    likes_expired: int = 0
    intros_reserved: int = 0  # feed slots actually given to a guaranteed introduction
    intros_shown: int = 0  # of those, how many the viewer saw (both still active)
    intros_liked: int = 0  # of those, how many the viewer liked
    feed_views: np.ndarray | None = None  # profiles each user actually saw in their feed
    empty_feed_days: np.ndarray | None = None  # days a user was active but saw no feed profile
    model_auc: float = float("nan")


def select_feed(S: np.ndarray, k: int, explore: int, rng: np.random.Generator) -> np.ndarray:
    """Each viewer's feed: the top (k - explore) by score, plus `explore` random picks.

    Random picks come from the viewer's remaining allowed candidates (finite
    score). Slots that can't be filled hold an index with score -inf, which
    the feed loop skips.
    """
    n_rows, n_cols = S.shape
    explore = max(0, min(explore, k))
    n_top = k - explore
    if n_top > 0:
        best = np.argpartition(-S, kth=min(n_top, n_cols) - 1, axis=1)[:, :n_top]
    else:
        best = np.zeros((n_rows, 0), dtype=np.int64)
    if explore == 0:
        return best
    R = np.where(np.isfinite(S), rng.random(S.shape, dtype=np.float32), -np.inf)
    R[np.arange(n_rows)[:, None], best] = -np.inf  # don't pick the same profile twice
    np.negative(R, out=R)
    rand = np.argpartition(R, kth=min(explore, n_cols) - 1, axis=1)[:, :explore]
    # A random slot with no allowed candidate left could repeat a best pick;
    # point it at a not-allowed (-inf) index instead, which the feed loop skips.
    empty = ~np.isfinite(np.take_along_axis(R, rand, axis=1))  # R is negated; inf stays inf
    if empty.any():
        rand[empty] = np.broadcast_to(np.argmin(S, axis=1)[:, None], rand.shape)[empty]
    return np.concatenate([best, rand], axis=1)


def apply_exposure_budget(
    S: np.ndarray,
    top: np.ndarray,
    horizon_days: int,
    priority: np.ndarray | None = None,
    rng: np.random.Generator | None = None,
) -> np.ndarray:
    """Limit how many viewers see each candidate today, so small pools last.

    A candidate's daily budget is (viewers who could still see them) /
    horizon_days, so each day uses about 1/horizon of what's left (about 37%
    of a pool is still unused after `horizon_days` days). With an rng the
    fraction is rounded randomly, so small pools get an unbiased rate (a
    budget of 0 on some days); without one it is rounded up.

    1. Where more feeds hold a candidate than the budget allows, the viewers
       with the highest `priority` (default: S) keep them.
    2. Each dropped slot is refilled with the viewer's best allowed profile
       that is not already in their feed and still has budget left; counts
       update as slots fill, so the budget always holds.
    3. A slot with nothing left to fill points at the viewer's own index,
       which is never allowed (S must be square with a -inf diagonal), so the
       feed loop skips it.
    Only dropped slots change. S is not modified.
    """
    n_rows, k = top.shape
    if S.shape[0] != S.shape[1] or np.isfinite(np.diagonal(S)).any():
        raise ValueError("S must be square with a -inf diagonal (self is never allowed)")
    prio = S if priority is None else priority
    remaining = np.isfinite(S).sum(axis=0) / horizon_days
    if rng is None:
        budget = np.ceil(remaining)
    else:
        whole = np.floor(remaining)
        budget = whole + (rng.random(remaining.shape[0]) < remaining - whole)
    budget = budget.astype(np.int64)
    top = top.copy()

    rr, kk = np.nonzero(np.isfinite(np.take_along_axis(S, top, axis=1)))
    cols = top[rr, kk]
    counts = np.bincount(cols, minlength=S.shape[1])
    dropped: dict[int, list[int]] = {}
    for c in np.flatnonzero(counts > budget):
        sel = np.flatnonzero(cols == c)
        order = sel[np.argsort(-prio[rr[sel], c], kind="stable")]
        for idx in order[budget[c]:]:
            v, pos = int(rr[idx]), int(kk[idx])
            top[v, pos] = v  # empty until refilled
            dropped.setdefault(v, []).append(pos)
        counts[c] = budget[c]

    full = counts >= budget
    for v, positions in dropped.items():
        row = np.where(full, -np.inf, S[v])
        row[top[v]] = -np.inf  # nothing already in the feed
        for pos in positions:
            c = int(np.argmax(row))
            if not np.isfinite(row[c]):
                break
            top[v, pos] = c
            row[c] = -np.inf
            counts[c] += 1
            if counts[c] >= budget[c]:
                full[c] = True
    return top


def apply_reservations(top: np.ndarray, S: np.ndarray, reserved: np.ndarray) -> set[tuple[int, int]]:
    """Put each viewer's reserved candidate into their feed, in place.

    reserved[v] is a candidate index or -1. The candidate replaces the
    viewer's lowest-scored slot (an empty, -inf slot if there is one).
    Reservations the viewer may not see (score -inf) or that are already in
    the feed change nothing. Returns the (viewer, candidate) pairs actually
    inserted.
    """
    inserted: set[tuple[int, int]] = set()
    for v in np.flatnonzero(reserved >= 0):
        c = int(reserved[v])
        if not np.isfinite(S[v, c]) or c in top[v]:
            continue
        top[v, int(np.argmin(S[v, top[v]]))] = c
        inserted.add((int(v), c))
    return inserted


def run_simulation(
    pop: Population, pairs: PairData, truth: GroundTruth, strategy: Strategy, cfg: SimConfig
) -> SimResult:
    rng = np.random.default_rng(cfg.seed)
    n = pop.size
    k = cfg.feed_size

    active = np.ones(n, dtype=bool)
    seen = np.zeros((n, n), dtype=bool)
    liked = np.zeros((n, n), dtype=bool)
    inbound: list[list[tuple[int, int]]] = [[] for _ in range(n)]  # (liker, day), oldest first
    stats = UserStats.empty(n)
    ev_v: list[int] = []
    ev_t: list[int] = []
    ev_y: list[bool] = []
    match_days: list[list[int]] = [[] for _ in range(n)]
    last_match_day = np.zeros(n, dtype=np.int32)
    recent = np.zeros(n, dtype=np.int32)
    # Days a user has been active on the app since their last match (or since
    # joining). The simulator has no voluntary dormancy, so every active day
    # counts, including days spent waiting on likes after running out of new
    # profiles. A real app should only count days the user actually opened it.
    active_days_unmatched = np.zeros(n, dtype=np.int32)
    matched_today = np.zeros(n, dtype=bool)

    res = SimResult(strategy=strategy.name, config=cfg)
    res.left_reason = np.zeros(n, dtype=np.int8)
    res.left_day = np.full(n, -1, dtype=np.int32)
    res.feed_views = np.zeros(n, dtype=np.int64)
    res.empty_feed_days = np.zeros(n, dtype=np.int64)
    if strategy.exposure_horizon and strategy.explore:
        raise ValueError("exposure_horizon can't be combined with explore slots yet")

    model = make_like_model(cfg.like_model, n_users=n, seed=cfg.seed)
    fitted_on = 0
    oos_y: list[np.ndarray] = []  # out-of-sample labels and scores, pooled over retrains
    oos_score: list[np.ndarray] = []
    p_hat = None

    def leave(u: int, reason: int, day: int) -> None:
        if active[u]:
            active[u] = False
            res.left_reason[u] = reason
            res.left_day[u] = day

    def decide(v: int, c: int) -> bool:
        p = truth.like_prob(v, c, int(recent[v]), cfg.fatigue_per_match)
        y = bool(rng.random() < p)
        seen[v, c] = True
        stats.sent_views[v] += 1
        stats.recv_views[c] += 1
        if y:
            stats.sent_likes[v] += 1
            stats.recv_likes[c] += 1
            liked[v, c] = True
        ev_v.append(v)
        ev_t.append(c)
        ev_y.append(y)
        return y

    def make_match(a: int, b: int, day: int) -> None:
        res.matches.append((a, b, day))
        for u in (a, b):
            match_days[u].append(day)
            last_match_day[u] = day
            recent[u] += 1
            active_days_unmatched[u] = 0
            matched_today[u] = True
        seen[a, b] = seen[b, a] = True
        p_ab = sigmoid(truth.logit[a, b])
        p_ba = sigmoid(truth.logit[b, a])
        if rng.random() < 0.1 + 0.4 * np.sqrt(p_ab * p_ba):
            # About 1 in 5 dates goes well enough to leave together; more with real chemistry.
            went_well = bool(rng.random() < sigmoid(1.5 * truth.chemistry[a, b] - 2.0))
            res.dates.append((a, b, day, went_well))
            if went_well:
                leave(a, FOUND_SOMEONE, day)
                leave(b, FOUND_SOMEONE, day)

    for day in range(cfg.days):
        # Matches older than 7 days stop counting towards fatigue.
        for u in range(n):
            if match_days[u] and day - match_days[u][0] >= 7:
                match_days[u] = [d for d in match_days[u] if day - d < 7]
                recent[u] = len(match_days[u])

        # Retrain the like model on everything logged so far.
        # Strategies that don't use the model skip it (and report no AUC).
        retrain_day = day >= cfg.warmup_days and (day - cfg.warmup_days) % cfg.retrain_every == 0
        if strategy.needs_model and retrain_day and ev_y:
            v_arr, t_arr, y_arr = np.array(ev_v), np.array(ev_t), np.array(ev_y)
            if model.fitted and len(y_arr) > fitted_on:
                # Out-of-sample check: score events logged since the last fit,
                # using the stats as they were at fit time (no peeking).
                new = slice(fitted_on, None)
                oos_y.append(y_arr[new])
                oos_score.append(model.score_new_events(v_arr[new], t_arr[new], pairs))
                res.model_auc = auc(np.concatenate(oos_y), np.concatenate(oos_score))
            model.fit_events(v_arr, t_arr, y_arr, stats, pairs)
            fitted_on = len(y_arr)
        p_hat = model.predict_matrix(stats, pairs) if model.fitted else None

        pending = np.array([len(q) for q in inbound], dtype=np.int32)
        p_true = None
        if strategy.needs_truth:  # simulation-only upper bound, see OracleStrategy
            p_true = sigmoid(truth.logit - np.float32(cfg.fatigue_per_match) * recent[:, None].astype(np.float32))
        ctx = RankContext(
            p_hat=p_hat,
            stats=stats,
            pending=pending,
            review_cap=cfg.inbound_review_cap,
            rng=rng,
            p_true=p_true,
            starvation=np.clip(active_days_unmatched / cfg.giveup_after_days, 0.0, 1.0).astype(np.float32),
            recent_matches=recent.copy(),
        )

        matched_today[:] = False

        # 1. Feed
        warming_up = strategy.needs_model and p_hat is None
        if warming_up:
            scores = rng.random((n, n), dtype=np.float32)
        else:
            scores = strategy.scores(ctx)
        candidate = pairs.eligible & ~seen & ~liked.T & active[None, :] & active[:, None]
        S = np.where(candidate, scores, -np.inf).astype(np.float32)
        top = select_feed(S, k, strategy.explore, rng)
        intro_pairs: set[tuple[int, int]] = set()
        if not warming_up:
            # Budget first, so guaranteed introductions are never dropped by it.
            if strategy.exposure_horizon:
                top = apply_exposure_budget(
                    S,
                    top,
                    strategy.exposure_horizon,
                    priority=strategy.exposure_priority(ctx, S),
                    # Own stream, so budget rounding doesn't shift the main random draws.
                    rng=np.random.default_rng([cfg.seed, day, 1]),
                )
            reserved = strategy.reserve(ctx, S, top)
            if reserved is not None:
                intro_pairs = apply_reservations(top, S, reserved)
                res.intros_reserved += len(intro_pairs)

        viewers = rng.permutation(np.flatnonzero(active))
        views_before_feed = res.feed_views.copy()
        for v in viewers:
            for c in top[v][np.argsort(-S[v, top[v]])]:
                if not np.isfinite(S[v, c]) or not (active[v] and active[c]) or seen[v, c]:
                    continue
                res.feed_views[v] += 1
                is_intro = (int(v), int(c)) in intro_pairs
                res.intros_shown += is_intro
                if decide(v, c):
                    res.likes_sent += 1
                    res.intros_liked += is_intro
                    if liked[c, v]:
                        inbound[v] = [(l, d) for l, d in inbound[v] if l != c]
                        make_match(v, c, day)
                    else:
                        inbound[c].append((v, day))

        res.empty_feed_days[viewers[res.feed_views[viewers] == views_before_feed[viewers]]] += 1

        # 2. Review inbound likes
        # Matches made in today's feed count from now on (strategies that
        # pace the review side need the live value, not the start-of-day copy).
        ctx.recent_matches = recent  # live: also reflects matches made during review
        for u in rng.permutation(np.flatnonzero(active)):
            if not active[u]:
                continue
            queue = []
            for liker, d in inbound[u]:
                if not active[liker] or seen[u, liker]:
                    continue
                if day - d >= cfg.like_expiry_days:
                    res.likes_expired += 1
                    continue
                queue.append((liker, d))
            if not queue:
                inbound[u] = []
                continue
            when = dict(queue)
            ordered = strategy.order_inbound(u, [l for l, _ in queue], ctx)
            reviewed = set()
            for liker in ordered[: cfg.inbound_review_cap]:
                if not (active[u] and active[liker]):
                    break
                reviewed.add(liker)
                if decide(u, liker):
                    make_match(u, liker, day)
            inbound[u] = [(l, when[l]) for l, _ in queue if l not in reviewed]

        active_days_unmatched[active & ~matched_today] += 1

        # 3. Bad churn: long stretches with no match
        quiet = active & (day - last_match_day >= cfg.giveup_after_days)
        for u in np.flatnonzero(quiet):
            if rng.random() < cfg.giveup_prob:
                leave(u, GAVE_UP, day)

    res.stats = stats
    return res
