"""Like predictor: estimates P(viewer likes candidate) from observable data only.

It never sees attractiveness or taste. It learns from logged decisions, the
same way a real app learns from swipes.

Features per (viewer, candidate) pair:
    0 candidate popularity  smoothed share of views that ended in a like
    1 viewer like rate      smoothed share of profiles the viewer liked
    2 age gap
    3 distance in km
    4 soft preference mismatches
    5 same intent
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .filters import PairData

N_FEATURES = 6
PRIOR_LIKES, PRIOR_VIEWS = 1.0, 3.0  # Laplace-style smoothing, prior rate 1/3


def sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-x))


@dataclass
class UserStats:
    """Running counts per user, updated by the simulator (or a real event log)."""

    recv_views: np.ndarray
    recv_likes: np.ndarray
    sent_views: np.ndarray
    sent_likes: np.ndarray

    @classmethod
    def empty(cls, n: int) -> "UserStats":
        z = lambda: np.zeros(n, dtype=np.float64)  # noqa: E731
        return cls(z(), z(), z(), z())

    def popularity(self) -> np.ndarray:
        return (self.recv_likes + PRIOR_LIKES) / (self.recv_views + PRIOR_VIEWS)

    def like_rate(self) -> np.ndarray:
        return (self.sent_likes + PRIOR_LIKES) / (self.sent_views + PRIOR_VIEWS)

    def copy(self) -> "UserStats":
        return UserStats(self.recv_views.copy(), self.recv_likes.copy(), self.sent_views.copy(), self.sent_likes.copy())


def event_features(
    viewers: np.ndarray, targets: np.ndarray, liked: np.ndarray | None, stats: UserStats, pairs: PairData
) -> np.ndarray:
    """Feature rows for (viewer, target) events.

    For training, pass `liked`: popularity and like rate then leave out the
    event itself, since `stats` already counts it. For scoring events the
    stats have not seen (for example against a snapshot taken at fit time),
    pass liked=None and no event is removed.
    """
    if liked is None:
        pop = stats.popularity()[targets]
        rate = stats.like_rate()[viewers]
    else:
        lk = liked.astype(np.float64)
        pop = (stats.recv_likes[targets] - lk + PRIOR_LIKES) / (stats.recv_views[targets] - 1 + PRIOR_VIEWS)
        rate = (stats.sent_likes[viewers] - lk + PRIOR_LIKES) / (stats.sent_views[viewers] - 1 + PRIOR_VIEWS)
    return np.column_stack(
        [
            pop,
            rate,
            pairs.age_gap[viewers, targets],
            pairs.km[viewers, targets],
            pairs.soft_mismatch[viewers, targets],
            pairs.same_intent[viewers, targets],
        ]
    ).astype(np.float64)


class LikeModel:
    """Logistic regression fitted with plain gradient descent on standardised features."""

    def __init__(self, l2: float = 1e-3, lr: float = 0.5, iters: int = 300):
        self.l2, self.lr, self.iters = l2, lr, iters
        self.mean = np.zeros(N_FEATURES)
        self.std = np.ones(N_FEATURES)
        self.w = np.zeros(N_FEATURES)
        self.b = 0.0
        self.fitted = False

    def fit(self, X: np.ndarray, y: np.ndarray) -> "LikeModel":
        self.mean = X.mean(axis=0)
        self.std = X.std(axis=0) + 1e-9
        Z = (X - self.mean) / self.std
        y = y.astype(np.float64)
        w, b, n = np.zeros(X.shape[1]), float(np.log((y.mean() + 1e-6) / (1 - y.mean() + 1e-6))), len(y)
        for _ in range(self.iters):
            p = sigmoid(Z @ w + b)
            err = p - y
            w -= self.lr * (Z.T @ err / n + self.l2 * w)
            b -= self.lr * err.mean()
        self.w, self.b, self.fitted = w, b, True
        return self

    def predict_rows(self, X: np.ndarray) -> np.ndarray:
        return sigmoid(((X - self.mean) / self.std) @ self.w + self.b)

    def fit_events(
        self, viewers: np.ndarray, targets: np.ndarray, liked: np.ndarray, stats: UserStats, pairs: PairData
    ) -> "LikeModel":
        """Fit on logged events. Keeps a snapshot of the stats for honest scoring of later events."""
        self.fit(event_features(viewers, targets, liked, stats, pairs), liked)
        self.snapshot = stats.copy()
        return self

    def predict_events(
        self, viewers: np.ndarray, targets: np.ndarray, stats: UserStats, pairs: PairData
    ) -> np.ndarray:
        """P(like) for events not counted in `stats`."""
        return self.predict_rows(event_features(viewers, targets, None, stats, pairs))

    def score_new_events(self, viewers: np.ndarray, targets: np.ndarray, pairs: PairData) -> np.ndarray:
        """Out-of-sample scores for events logged after the last fit, using the stats as they were then."""
        return self.predict_events(viewers, targets, self.snapshot, pairs)

    def _base_logit_rows(self, X: np.ndarray) -> np.ndarray:
        return ((X - self.mean) / self.std) @ self.w + self.b

    def predict_matrix(self, stats: UserStats, pairs: PairData) -> np.ndarray:
        """P(viewer likes candidate) for every pair, as float32 (N, N)."""
        return sigmoid(self._base_logit_matrix(stats, pairs))

    def _base_logit_matrix(self, stats: UserStats, pairs: PairData) -> np.ndarray:
        w = self.w / self.std
        b = self.b - float(np.sum(self.mean * w))
        logit = np.full(pairs.km.shape, b, dtype=np.float32)
        logit += (w[0] * stats.popularity()).astype(np.float32)[None, :]
        logit += (w[1] * stats.like_rate()).astype(np.float32)[:, None]
        logit += np.float32(w[2]) * pairs.age_gap
        logit += np.float32(w[3]) * pairs.km
        logit += np.float32(w[4]) * pairs.soft_mismatch
        logit += np.float32(w[5]) * pairs.same_intent
        return logit


class TasteModel(LikeModel):
    """Logistic model plus learned per-user taste (collaborative filtering).

    Each user gets two small vectors: `taste` (what they are drawn to, learned
    from who they like) and `appeal` (what they offer, learned from who likes
    them). P(v likes c) = sigmoid(logistic part + taste[v] . appeal[c]).

    Training, each retrain:
    - the most recent `val_share` of events is held out for early stopping;
    - the logistic part is fitted on the rest, then the factors learn what it
      misses, starting from the previous fit (warm start);
    - the factors carry a Gaussian prior worth `prior` events, and each
      user's step is scaled by 1 / (their event count + shrink); users with
      few events stay near zero and fall back to the logistic part (graceful
      cold start);
    - training stops when held-out log loss stops improving, and the best
      factors are kept, so repeated retrains cannot pile up overfitting.

    Known trade-off: the newest `val_share` of events only decides when to
    stop and never trains the factors themselves.
    """

    MIN_TRAIN_EVENTS = 200
    MIN_VAL_EVENTS = 50

    def __init__(self, n_users: int, dims: int = 8, prior: float = 5.0, lr: float = 2.0,
                 max_epochs: int = 100, min_epochs: int = 10, shrink: float = 20.0, val_share: float = 0.1,
                 patience: int = 5, init_scale: float = 0.1, seed: int = 0):
        super().__init__()
        rng = np.random.default_rng(seed)
        # Small but non-zero start: exactly zero is a saddle point for a product of factors.
        self.taste = rng.normal(0, init_scale, (n_users, dims))
        self.appeal = rng.normal(0, init_scale, (n_users, dims))
        self.prior, self.f_lr, self.max_epochs = prior, lr, max_epochs
        self.shrink, self.val_share, self.patience, self.min_epochs = shrink, val_share, patience, min_epochs
        self.epochs_run = 0

    @staticmethod
    def _scatter(idx: np.ndarray, err: np.ndarray, other: np.ndarray, n: int) -> np.ndarray:
        """Sum err * other per user (faster than np.add.at)."""
        return np.stack(
            [np.bincount(idx, weights=err * other[:, j], minlength=n) for j in range(other.shape[1])], axis=1
        )

    @staticmethod
    def _log_loss(y: np.ndarray, p: np.ndarray) -> float:
        p = np.clip(p, 1e-7, 1 - 1e-7)
        return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))

    def fit_events(self, viewers, targets, liked, stats, pairs) -> "TasteModel":
        n_users = self.taste.shape[0]
        y = liked.astype(np.float64)
        X = event_features(viewers, targets, liked, stats, pairs)
        cut = int(len(y) * (1 - self.val_share))
        if cut < self.MIN_TRAIN_EVENTS or len(y) - cut < self.MIN_VAL_EVENTS:
            # Too little history to hold any out: fit the logistic part on
            # everything and leave the taste factors as they are.
            self.fit(X, liked)
            self.snapshot = stats.copy()
            self.epochs_run = 0
            return self
        tr, va = slice(0, cut), slice(cut, None)

        self.fit(X[tr], liked[tr])
        base_tr, base_va = self._base_logit_rows(X[tr]), self._base_logit_rows(X[va])
        v_tr, t_tr, y_tr = viewers[tr], targets[tr], y[tr]
        v_va, t_va, y_va = viewers[va], targets[va], y[va]
        v_den = (np.bincount(v_tr, minlength=n_users) + self.shrink)[:, None]
        t_den = (np.bincount(t_tr, minlength=n_users) + self.shrink)[:, None]

        def val_loss() -> float:
            dot = np.einsum("ij,ij->i", self.taste[v_va], self.appeal[t_va])
            return self._log_loss(y_va, sigmoid(base_va + dot))

        best = (val_loss(), self.taste.copy(), self.appeal.copy())
        bad, self.epochs_run = 0, 0
        for _ in range(self.max_epochs):
            tv, at = self.taste[v_tr], self.appeal[t_tr]
            err = sigmoid(base_tr + np.einsum("ij,ij->i", tv, at)) - y_tr
            g_taste = self._scatter(v_tr, err, at, n_users)
            g_appeal = self._scatter(t_tr, err, tv, n_users)
            # Gradient of (summed log loss + prior/2 * |factors|^2), scaled per user by
            # 1 / (events + shrink). The prior counts like `prior` events pulling to zero,
            # so a user with one or two events barely moves.
            self.taste -= self.f_lr * (g_taste + self.prior * self.taste) / v_den
            self.appeal -= self.f_lr * (g_appeal + self.prior * self.appeal) / t_den
            self.epochs_run += 1
            loss = val_loss()
            if loss < best[0] - 1e-5:
                best, bad = (loss, self.taste.copy(), self.appeal.copy()), 0
            else:
                bad += 1
                if bad >= self.patience and self.epochs_run >= self.min_epochs:
                    break
        _, self.taste, self.appeal = best
        self.snapshot = stats.copy()
        return self

    def predict_events(self, viewers, targets, stats, pairs) -> np.ndarray:
        X = event_features(viewers, targets, None, stats, pairs)
        dot = np.einsum("ij,ij->i", self.taste[viewers], self.appeal[targets])
        return sigmoid(self._base_logit_rows(X) + dot)

    def predict_matrix(self, stats: UserStats, pairs: PairData) -> np.ndarray:
        logit = self._base_logit_matrix(stats, pairs)
        logit += self.taste.astype(np.float32) @ self.appeal.astype(np.float32).T
        return sigmoid(logit)


LIKE_MODELS = {
    "logistic": lambda n_users, seed: LikeModel(),
    "taste": lambda n_users, seed: TasteModel(n_users=n_users, seed=seed),
}


def make_like_model(kind: str, n_users: int, seed: int = 0) -> LikeModel:
    if kind not in LIKE_MODELS:
        raise ValueError(f"unknown like model {kind!r}; choose from {sorted(LIKE_MODELS)}")
    return LIKE_MODELS[kind](n_users, seed)


def auc(y_true: np.ndarray, scores: np.ndarray) -> float:
    """Area under the ROC curve via the rank-sum formula."""
    y = y_true.astype(bool)
    n_pos, n_neg = int(y.sum()), int((~y).sum())
    if n_pos == 0 or n_neg == 0:
        return float("nan")
    ranks = np.empty(len(scores))
    ranks[np.argsort(scores, kind="mergesort")] = np.arange(1, len(scores) + 1)
    return float((ranks[y].sum() - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg))
