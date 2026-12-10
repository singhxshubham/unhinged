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


def event_features(
    viewers: np.ndarray, targets: np.ndarray, liked: np.ndarray, stats: UserStats, pairs: PairData
) -> np.ndarray:
    """Training rows. Popularity and like rate leave out the event itself to avoid leakage."""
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
        return self.fit(event_features(viewers, targets, liked, stats, pairs), liked)

    def predict_events(
        self, viewers: np.ndarray, targets: np.ndarray, liked: np.ndarray, stats: UserStats, pairs: PairData
    ) -> np.ndarray:
        return self.predict_rows(event_features(viewers, targets, liked, stats, pairs))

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

    The logistic part is fitted first; the factors then learn what it misses.
    Users with little history keep factors near zero and fall back to the
    logistic part, so cold start degrades gracefully.
    """

    def __init__(self, n_users: int, dims: int = 8, l2_factors: float = 0.02, lr: float = 0.5,
                 epochs: int = 80, seed: int = 0):
        super().__init__()
        rng = np.random.default_rng(seed)
        self.taste = rng.normal(0, 0.05, (n_users, dims))
        self.appeal = rng.normal(0, 0.05, (n_users, dims))
        self.l2_factors, self.f_lr, self.epochs = l2_factors, lr, epochs

    def fit_events(self, viewers, targets, liked, stats, pairs) -> "TasteModel":
        X = event_features(viewers, targets, liked, stats, pairs)
        self.fit(X, liked)
        base = self._base_logit_rows(X)
        y = liked.astype(np.float64)
        n_users = self.taste.shape[0]
        # Normalise each user's gradient by how many events they have, so busy
        # users don't get huge steps and quiet users still move.
        v_count = np.maximum(np.bincount(viewers, minlength=n_users), 1)[:, None]
        t_count = np.maximum(np.bincount(targets, minlength=n_users), 1)[:, None]
        for _ in range(self.epochs):  # warm-started from the previous fit
            tv, at = self.taste[viewers], self.appeal[targets]
            err = sigmoid(base + np.einsum("ij,ij->i", tv, at)) - y
            g_taste = np.zeros_like(self.taste)
            g_appeal = np.zeros_like(self.appeal)
            np.add.at(g_taste, viewers, err[:, None] * at)
            np.add.at(g_appeal, targets, err[:, None] * tv)
            self.taste -= self.f_lr * (g_taste / v_count + self.l2_factors * self.taste)
            self.appeal -= self.f_lr * (g_appeal / t_count + self.l2_factors * self.appeal)
        return self

    def predict_events(self, viewers, targets, liked, stats, pairs) -> np.ndarray:
        X = event_features(viewers, targets, liked, stats, pairs)
        dot = np.einsum("ij,ij->i", self.taste[viewers], self.appeal[targets])
        return sigmoid(self._base_logit_rows(X) + dot)

    def predict_matrix(self, stats: UserStats, pairs: PairData) -> np.ndarray:
        logit = self._base_logit_matrix(stats, pairs)
        logit += (self.taste @ self.appeal.T).astype(np.float32)
        return sigmoid(logit).astype(np.float32)


LIKE_MODELS = {"logistic", "taste"}


def make_like_model(kind: str, n_users: int, seed: int = 0) -> LikeModel:
    if kind == "logistic":
        return LikeModel()
    if kind == "taste":
        return TasteModel(n_users=n_users, seed=seed)
    raise ValueError(f"unknown like model {kind!r}; choose from {sorted(LIKE_MODELS)}")


def auc(y_true: np.ndarray, scores: np.ndarray) -> float:
    """Area under the ROC curve via the rank-sum formula."""
    y = y_true.astype(bool)
    n_pos, n_neg = int(y.sum()), int((~y).sum())
    if n_pos == 0 or n_neg == 0:
        return float("nan")
    ranks = np.empty(len(scores))
    ranks[np.argsort(scores, kind="mergesort")] = np.arange(1, len(scores) + 1)
    return float((ranks[y].sum() - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg))
