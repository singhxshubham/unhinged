"""Outcome metrics. The headline is couples who left together, not engagement."""

from __future__ import annotations

import numpy as np

from .population import FEMALE, MALE, Population
from .simulation import FOUND_SOMEONE, GAVE_UP, SimResult


def gini(values: np.ndarray) -> float:
    """0 = attention spread evenly, close to 1 = a few people get almost all of it."""
    x = np.sort(np.asarray(values, dtype=np.float64))
    n = x.size
    if n == 0 or x.sum() == 0:
        return 0.0
    cum = np.cumsum(x)
    return float((n + 1 - 2 * (cum / cum[-1]).sum()) / n)


def _share(mask: np.ndarray, group: np.ndarray) -> float:
    return float(mask[group].mean()) if group.any() else float("nan")


def summarise(res: SimResult, pop: Population) -> dict[str, float]:
    n = pop.size
    men, women = pop.gender == MALE, pop.gender == FEMALE

    matched = np.zeros(n, dtype=bool)
    for a, b, _ in res.matches:
        matched[a] = matched[b] = True
    dated = np.zeros(n, dtype=bool)
    for a, b, _, _ in res.dates:
        dated[a] = dated[b] = True

    days_active = np.where(res.left_day >= 0, res.left_day + 1, res.config.days)
    found = res.left_reason == FOUND_SOMEONE
    gave_up = res.left_reason == GAVE_UP
    couples = sum(1 for d in res.dates if d[3])

    return {
        "couples_left_together": couples,
        "pct_users_found_someone": 100 * float(found.mean()),
        "pct_men_found_someone": 100 * _share(found, men),
        "pct_women_found_someone": 100 * _share(found, women),
        "pct_gave_up": 100 * float(gave_up.mean()),
        "pct_men_gave_up": 100 * _share(gave_up, men),
        "pct_women_gave_up": 100 * _share(gave_up, women),
        "matches": len(res.matches),
        "dates": len(res.dates),
        "pct_men_with_match": 100 * _share(matched, men),
        "pct_women_with_match": 100 * _share(matched, women),
        "pct_men_with_date": 100 * _share(dated, men),
        "matches_per_100_likes": 100 * len(res.matches) / max(res.likes_sent, 1),
        "likes_expired_unseen": res.likes_expired,
        "feed_views_per_day_men": float(res.feed_views[men].sum() / max(days_active[men].sum(), 1)),
        "feed_views_per_day_women": float(res.feed_views[women].sum() / max(days_active[women].sum(), 1)),
        "pct_days_empty_feed_men": 100 * float(res.empty_feed_days[men].sum() / max(days_active[men].sum(), 1)),
        "pct_days_empty_feed_women": 100 * float(res.empty_feed_days[women].sum() / max(days_active[women].sum(), 1)),
        "intros_reserved": res.intros_reserved,
        "intros_liked": res.intros_liked,
        "gini_likes_received_men": gini(res.stats.recv_likes[men]),
        "gini_likes_received_women": gini(res.stats.recv_likes[women]),
        "model_auc": res.model_auc,
    }


METRIC_LABELS = {
    "couples_left_together": "Couples who left together",
    "pct_users_found_someone": "% users who found someone",
    "pct_men_found_someone": "% men who found someone",
    "pct_women_found_someone": "% women who found someone",
    "pct_gave_up": "% users who gave up",
    "pct_men_gave_up": "% men who gave up",
    "pct_women_gave_up": "% women who gave up",
    "matches": "Matches",
    "dates": "Dates",
    "pct_men_with_match": "% men with 1+ match",
    "pct_women_with_match": "% women with 1+ match",
    "pct_men_with_date": "% men with 1+ date",
    "matches_per_100_likes": "Matches per 100 likes",
    "likes_expired_unseen": "Likes expired unseen",
    "feed_views_per_day_men": "Feed profiles seen per day, men",
    "feed_views_per_day_women": "Feed profiles seen per day, women",
    "pct_days_empty_feed_men": "% active days with an empty feed, men",
    "pct_days_empty_feed_women": "% active days with an empty feed, women",
    "intros_reserved": "Guaranteed introductions",
    "intros_liked": "Introductions liked",
    "gini_likes_received_men": "Gini of likes to men",
    "gini_likes_received_women": "Gini of likes to women",
    "model_auc": "Like model AUC (out of sample; n/a if unused)",
}


def to_markdown(rows: dict[str, dict[str, float]]) -> str:
    """rows: strategy name -> summary. Metrics as rows, strategies as columns."""
    names = list(rows)
    lines = ["| Metric | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for key, label in METRIC_LABELS.items():
        cells = []
        for name in names:
            v = rows[name][key]
            if isinstance(v, float) and np.isnan(v):
                cells.append("n/a")
            elif key.startswith(("pct_", "matches_per", "feed_views")):
                cells.append(f"{v:.1f}")
            elif key.startswith(("gini", "model")):
                cells.append(f"{v:.2f}")
            else:
                cells.append(f"{v:,.0f}")
        lines.append(f"| {label} | " + " | ".join(cells) + " |")
    return "\n".join(lines)
