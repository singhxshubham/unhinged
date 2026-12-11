"""Ranking strategies: which profiles each user sees today, and in what order
they review the people who already liked them.

Each strategy returns a score matrix [viewer, candidate]; higher is shown
first. The simulator applies eligibility, already-seen and active-user masks,
so strategies only have to rank.

- random       baseline, no intelligence
- popularity   shows the most-liked profiles to everyone (the engagement
               trap: aspirational profiles that rarely like you back)
- one_sided    P(viewer likes candidate): what a plain recommender optimises
- reciprocal   harmonic mean of P(v likes c) and P(c likes v)
- reciprocal_capacity
               reciprocal, discounted for candidates already buried in
               unreviewed likes, and inbound likes reviewed best-first
- fair_exposure
               reciprocal_capacity, plus a boost for users who have gone
               active days without a match, only in feeds of people more
               likely than usual to like them
- intro_floor  reciprocal_capacity, plus one guaranteed introduction a day
               for each starved user, to the viewer with the best mutual
               score for them
- paced_mix    reciprocal_capacity for 3 of 5 daily slots, random for 2
- paced_busy   viewers with a match in the last 7 days get a random
               (capacity-discounted) feed; best picks go to people who
               are currently dry
- paced_inbound
               paced_busy, plus busy users review incoming likes in arrival
               order instead of best first
- paced_pool   paced_inbound, plus a daily exposure budget so people with
               small eligible pools aren't shown to all of them at once
- oracle       reciprocal_capacity with the true like odds (simulation-only
               upper bound)
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .predictor import UserStats, sigmoid


@dataclass
class RankContext:
    p_hat: np.ndarray | None  # model's P(viewer likes candidate), (N, N)
    stats: UserStats
    pending: np.ndarray  # unreviewed inbound likes per user
    review_cap: int  # inbound likes a user can review per day
    rng: np.random.Generator
    p_true: np.ndarray | None = None  # true like odds, only filled for the oracle
    # 0 = just joined or matched today, 1 = no match for giveup_after_days active days or more
    starvation: np.ndarray | None = None
    recent_matches: np.ndarray | None = None  # matches in the last 7 days, per user


def harmonic_mean(p_ab: np.ndarray, p_ba: np.ndarray) -> np.ndarray:
    """Mutual-interest score. Near zero if either side is unlikely to be interested."""
    return 2 * p_ab * p_ba / (p_ab + p_ba + 1e-9)


class Strategy:
    name = "base"
    needs_model = False
    needs_truth = False
    explore = 0  # daily feed slots filled with random eligible profiles instead of top scores
    exposure_horizon: int | None = None  # spread each candidate's remaining pool over this many days

    def scores(self, ctx: RankContext) -> np.ndarray:
        raise NotImplementedError

    def order_inbound(self, user: int, likers: list[int], ctx: RankContext) -> list[int]:
        """Default: most recent likes first (the list is kept oldest first)."""
        return likers[::-1]

    def exposure_priority(self, ctx: RankContext, S: np.ndarray) -> np.ndarray | None:
        """Who keeps a candidate when the exposure budget is tight. Default: the scores S."""
        return None

    def reserve(self, ctx: RankContext, S: np.ndarray, top: np.ndarray) -> np.ndarray | None:
        """Optional guaranteed introductions: reserved[v] = candidate or -1.

        S is the masked score matrix (-inf where the viewer may not see the
        candidate); top holds each viewer's current feed. Default: none.
        """
        return None


class RandomStrategy(Strategy):
    name = "random"

    def scores(self, ctx: RankContext) -> np.ndarray:
        n = ctx.pending.shape[0]
        return ctx.rng.random((n, n), dtype=np.float32)


class PopularityStrategy(Strategy):
    name = "popularity"

    def scores(self, ctx: RankContext) -> np.ndarray:
        n = ctx.pending.shape[0]
        pop = ctx.stats.popularity().astype(np.float32)
        noise = ctx.rng.random((n, n), dtype=np.float32) * 1e-3
        return pop[None, :] + noise


class OneSidedStrategy(Strategy):
    name = "one_sided"
    needs_model = True

    def scores(self, ctx: RankContext) -> np.ndarray:
        return ctx.p_hat


class ReciprocalStrategy(Strategy):
    name = "reciprocal"
    needs_model = True

    def scores(self, ctx: RankContext) -> np.ndarray:
        return harmonic_mean(ctx.p_hat, ctx.p_hat.T)


class ReciprocalCapacityStrategy(Strategy):
    name = "reciprocal_capacity"
    needs_model = True

    def scores(self, ctx: RankContext) -> np.ndarray:
        mutual = harmonic_mean(ctx.p_hat, ctx.p_hat.T)
        # A candidate with a long unreviewed queue probably won't see a new
        # like in time, so showing them adds rejection without adding matches.
        capacity = 1.0 / (1.0 + ctx.pending.astype(np.float32) / ctx.review_cap)
        return mutual * capacity[None, :]

    def order_inbound(self, user: int, likers: list[int], ctx: RankContext) -> list[int]:
        if ctx.p_hat is None:
            return super().order_inbound(user, likers, ctx)
        return sorted(likers, key=lambda liker: -float(ctx.p_hat[user, liker]))


class FairExposureStrategy(ReciprocalCapacityStrategy):
    """Reciprocal plus capacity, with a boost for people who have gone a while without a match.

    Starvation counts active days since the last match (0 to 1). The boost is
    gated twice:
    - on the viewer: only where the viewer is more likely than their own
      usual like rate to like the starved person, because that is the like the
      starved person needs;
    - on the candidate: scaled down as their likes queue fills (full lift
      with an empty queue, none with a full one), so a busy starved user is
      never pushed above an equally good candidate with room.
    """

    name = "fair_exposure"
    boost = 1.0  # a fully starved candidate's score is at most multiplied by (1 + boost)
    gate_width = 0.05  # softness of the viewer-interest gate

    def scores(self, ctx: RankContext) -> np.ndarray:
        base = super().scores(ctx)
        if ctx.starvation is None:
            return base
        like_rate = ctx.stats.like_rate().astype(np.float32)
        interest = sigmoid((ctx.p_hat - like_rate[:, None]) / self.gate_width).astype(np.float32)
        has_room = np.clip(1.0 - ctx.pending / ctx.review_cap, 0.0, 1.0).astype(np.float32)
        lift = 1.0 + self.boost * (ctx.starvation * has_room)[None, :] * interest
        return base * lift


class IntroFloorStrategy(ReciprocalCapacityStrategy):
    """Reciprocal plus capacity, plus one guaranteed introduction a day for starved users.

    A user is starved when starvation >= `threshold` (with the default
    10-day give-up window, 0.3 means 3 active days without a match) and
    their likes queue has room. Each starved user is added to one viewer's
    feed today: the free viewer with the best mutual score for them, among
    viewers who
    - don't already have them in today's feed (that would add nothing), and
    - are more likely than their own usual like rate to like them (so the
      slot is a real chance, not a likely rejection).
    Most-starved users go first; each viewer gives at most one reserved slot
    a day.
    """

    name = "intro_floor"
    threshold = 0.3

    def reserve(self, ctx: RankContext, S: np.ndarray, top: np.ndarray) -> np.ndarray | None:
        if ctx.starvation is None or ctx.p_hat is None:
            return None
        n = S.shape[0]
        out = np.full(n, -1, dtype=np.int64)
        room = ctx.pending < ctx.review_cap
        starved = np.flatnonzero((ctx.starvation >= self.threshold) & room)
        starved = starved[np.isfinite(S[:, starved]).any(axis=0)]  # skip users nobody can see (e.g. left)
        if starved.size == 0:
            return out
        in_top = np.zeros(S.shape, dtype=bool)
        in_top[np.arange(n)[:, None], top] = True
        interested = ctx.p_hat > ctx.stats.like_rate().astype(np.float32)[:, None]
        tie_break = ctx.rng.random(starved.size)
        order = starved[np.lexsort((tie_break, -ctx.starvation[starved]))]
        free = np.ones(n, dtype=bool)
        for c in order:
            col = np.where(free & ~in_top[:, c] & interested[:, c], S[:, c], -np.inf)
            v = int(np.argmax(col))
            if not np.isfinite(col[v]):
                continue
            out[v] = c
            free[v] = False
        return out


class PacedMixStrategy(ReciprocalCapacityStrategy):
    """Reciprocal plus capacity for most of the feed, random picks for the rest.

    Mutual ranking front-loads everyone's best options into the first days,
    after which matches dry up. Mixing `explore` random slots into each
    day's feed spreads good options over time.
    """

    name = "paced_mix"
    explore = 2  # of the daily feed slots
    # Known confound: this changes two things at once (only 3 top picks a
    # day, and 2 random ones). A 3-slot control would separate them.


class PacedBusyStrategy(ReciprocalCapacityStrategy):
    """Save the best introductions for people who are currently dry.

    A viewer with a match in the last 7 days gets an exploratory feed today:
    random order, still discounted for candidates with full likes queues.
    Viewers with no recent match get the best mutual picks. This stops
    mutual ranking from using up everyone's best options in the first days.

    In the simulator a "recent match" is a fatigue proxy, not "something
    going": matches don't stay open, so it also covers matches that led to a
    bad date or no date. Inbound likes are not paced here (busy users still
    review their best likers first); see PacedInboundStrategy.
    """

    name = "paced_busy"

    def scores(self, ctx: RankContext) -> np.ndarray:
        out = super().scores(ctx)  # a new array, safe to edit
        if ctx.recent_matches is None:
            return out
        busy = ctx.recent_matches > 0
        if busy.any():
            capacity = 1.0 / (1.0 + ctx.pending.astype(np.float32) / ctx.review_cap)
            noise = ctx.rng.random((int(busy.sum()), out.shape[1]), dtype=np.float32)
            out[busy] = noise * capacity[None, :]
        return out

    def exposure_priority(self, ctx: RankContext, S: np.ndarray) -> np.ndarray | None:
        """Busy viewers' scores are random, so they rank below every real score."""
        if ctx.recent_matches is None:
            return None
        busy = ctx.recent_matches > 0
        finite = S[np.isfinite(S)]
        if finite.size == 0:
            return S
        offset = float(finite.max() - finite.min()) + 1.0  # puts every busy score below every dry one
        return np.where(busy[:, None], S - offset, S)


class PacedInboundStrategy(PacedBusyStrategy):
    """paced_busy, plus pacing on the receiving side.

    A user with a match in the last 7 days (including earlier today) reviews
    incoming likes in arrival order, oldest first, instead of best first.
    Users with no recent match still review best first.

    What this actually does: busy users are mostly popular users with long
    queues. Arrival order spreads their limited daily reviews across more
    distinct likers and reviews likes before they expire, instead of always
    answering the same top likers. It does NOT reliably hold the best likers
    back for later: the busy window and like expiry are both 7 days, so a
    like that arrives while someone is busy usually expires before they stop
    being busy. A deadline-aware order (best first among likes about to
    expire) is a possible refinement.
    """

    name = "paced_inbound"

    def order_inbound(self, user: int, likers: list[int], ctx: RankContext) -> list[int]:
        if ctx.recent_matches is not None and ctx.recent_matches[user] > 0:
            return list(likers)  # the queue is kept oldest first
        return super().order_inbound(user, likers, ctx)


class PacedPoolStrategy(PacedInboundStrategy):
    """paced_inbound, plus a daily exposure budget per candidate.

    Mutual ranking shows people with small eligible pools to most of their
    best matches in the first few days; once they've all passed, nobody new
    is left and the person gives up (mostly women with strict filters). The
    budget lets each candidate be shown to about 1/`exposure_horizon` of
    their remaining pool a day. When the budget is tight, dry viewers keep a
    candidate ahead of busy ones (see PacedBusyStrategy.exposure_priority).
    """

    name = "paced_pool"
    exposure_horizon = 25


class OracleStrategy(ReciprocalCapacityStrategy):
    """Reciprocal plus capacity, but with the true like odds instead of the model.

    Impossible in a real app. It exists to show how much a better like model
    could add on top of the same ranking logic.
    """

    name = "oracle"
    needs_model = False
    needs_truth = True

    def scores(self, ctx: RankContext) -> np.ndarray:
        return super().scores(RankContext(**{**ctx.__dict__, "p_hat": ctx.p_true}))

    def order_inbound(self, user: int, likers: list[int], ctx: RankContext) -> list[int]:
        return sorted(likers, key=lambda liker: -float(ctx.p_true[user, liker]))


ALL_STRATEGIES: dict[str, type[Strategy]] = {
    cls.name: cls
    for cls in (
        RandomStrategy,
        PopularityStrategy,
        OneSidedStrategy,
        ReciprocalStrategy,
        ReciprocalCapacityStrategy,
        FairExposureStrategy,
        IntroFloorStrategy,
        PacedMixStrategy,
        PacedBusyStrategy,
        PacedInboundStrategy,
        PacedPoolStrategy,
        OracleStrategy,
    )
}
