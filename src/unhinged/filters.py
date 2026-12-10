"""Pairwise matrices and mutual hard filters.

All matrices are (N, N) and read as [viewer, candidate].
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .population import Population

EARTH_RADIUS_KM = 6371.0


def distance_km(pop: Population) -> np.ndarray:
    """Haversine distance between every pair of users."""
    lat = np.radians(pop.lat)
    lon = np.radians(pop.lon)
    dlat = lat[:, None] - lat[None, :]
    dlon = lon[:, None] - lon[None, :]
    a = np.sin(dlat / 2) ** 2 + np.cos(lat)[:, None] * np.cos(lat)[None, :] * np.sin(dlon / 2) ** 2
    return (2 * EARTH_RADIUS_KM * np.arcsin(np.sqrt(np.clip(a, 0, 1)))).astype(np.float32)


def preference_violations(pop: Population) -> dict[str, np.ndarray]:
    """For each dealbreaker-able field, True where the candidate fails the viewer's preference."""
    return {
        "intent": ~pop.accept_intent[:, pop.intent],
        "kids": ~pop.accept_kids[:, pop.kids],
        "smoking": ~pop.accept_smoker[:, None] & pop.smokes[None, :],
        "drinking": ~pop.accept_drinker[:, None] & pop.drinks[None, :],
        "diet": ~pop.accept_diet[:, pop.diet],
    }


@dataclass
class PairData:
    """Static pair facts computed once per population."""

    km: np.ndarray  # float32
    age_gap: np.ndarray  # float32, |age_v - age_c|
    soft_mismatch: np.ndarray  # int8, soft preferences the candidate fails
    same_intent: np.ndarray  # bool
    one_way_ok: np.ndarray  # bool, candidate passes all of the viewer's hard filters
    eligible: np.ndarray  # bool, both pass each other's hard filters


def build_pair_data(pop: Population) -> PairData:
    km = distance_km(pop)
    age_gap = np.abs(pop.age[:, None].astype(np.float32) - pop.age[None, :].astype(np.float32))

    ok = pop.gender[None, :] == pop.seeks[:, None]
    ok &= (pop.age[None, :] >= pop.age_min[:, None]) & (pop.age[None, :] <= pop.age_max[:, None])
    ok &= km <= pop.max_km[:, None]

    violations = preference_violations(pop)
    hard = {
        "intent": pop.hard_intent,
        "kids": pop.hard_kids,
        "smoking": pop.hard_smoking,
        "drinking": pop.hard_drinking,
        "diet": pop.hard_diet,
    }
    soft_mismatch = np.zeros(ok.shape, dtype=np.int8)
    for field, viol in violations.items():
        is_hard = hard[field][:, None]
        ok &= ~(viol & is_hard)
        soft_mismatch += (viol & ~is_hard).astype(np.int8)

    eligible = ok & ok.T
    np.fill_diagonal(eligible, False)

    return PairData(
        km=km,
        age_gap=age_gap,
        soft_mismatch=soft_mismatch,
        same_intent=pop.intent[:, None] == pop.intent[None, :],
        one_way_ok=ok,
        eligible=eligible,
    )
