"""Simulated user base for one city.

Every user has two kinds of attributes:

- Stated fields: what a real app would collect at sign-up (age, location,
  intent, kids, smoking, drinking, diet) plus preferences on each, and a flag
  per preference saying whether it is a dealbreaker.
- Hidden fields: attractiveness and a taste vector. Only the simulator's
  ground truth uses them. The matching engine never sees them, just like a
  real app never sees "true chemistry".

Arrays are stored column-wise (one numpy array per field) so the engine can
work on whole populations at once.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

FEMALE, MALE = 0, 1

INTENTS = ("marriage", "long_term", "figuring_out")
KIDS = ("yes", "no", "unsure")
DIETS = ("veg", "egg", "nonveg")

# Rough centres of Bangalore localities (lat, lon).
BANGALORE_AREAS = {
    "Koramangala": (12.9352, 77.6245),
    "Indiranagar": (12.9784, 77.6408),
    "Whitefield": (12.9698, 77.7500),
    "Marathahalli": (12.9591, 77.6974),
    "HSR Layout": (12.9116, 77.6474),
    "Bellandur": (12.9304, 77.6784),
    "Electronic City": (12.8452, 77.6602),
    "Jayanagar": (12.9250, 77.5938),
    "Malleshwaram": (13.0035, 77.5709),
    "Hebbal": (13.0358, 77.5970),
}

TASTE_DIMS = 4


@dataclass
class Population:
    # Stated profile
    gender: np.ndarray  # int8, FEMALE or MALE
    seeks: np.ndarray  # int8, gender the user wants to see
    age: np.ndarray  # int16
    lat: np.ndarray  # float64
    lon: np.ndarray  # float64
    intent: np.ndarray  # int8 index into INTENTS
    kids: np.ndarray  # int8 index into KIDS
    smokes: np.ndarray  # bool
    drinks: np.ndarray  # bool
    diet: np.ndarray  # int8 index into DIETS

    # Stated preferences (always hard: age and distance)
    age_min: np.ndarray
    age_max: np.ndarray
    max_km: np.ndarray

    # Stated preferences that the user can mark as dealbreakers
    accept_intent: np.ndarray  # bool (N, len(INTENTS))
    accept_kids: np.ndarray  # bool (N, len(KIDS))
    accept_smoker: np.ndarray  # bool
    accept_drinker: np.ndarray  # bool
    accept_diet: np.ndarray  # bool (N, len(DIETS))
    hard_intent: np.ndarray  # bool
    hard_kids: np.ndarray
    hard_smoking: np.ndarray
    hard_drinking: np.ndarray
    hard_diet: np.ndarray

    # Hidden, simulator-only
    attractiveness: np.ndarray  # float, N(0, 1)
    traits: np.ndarray  # float (N, TASTE_DIMS): what a person is like
    taste: np.ndarray  # float (N, TASTE_DIMS): what a person is drawn to

    @property
    def size(self) -> int:
        return int(self.gender.shape[0])


def _accept_matrix(own: np.ndarray, rules: dict[int, list[float]], rng: np.random.Generator) -> np.ndarray:
    """For each user, draw which values they accept given their own value.

    rules[v] lists, for a user whose own value is v, the probability of
    accepting each possible value.
    """
    n = own.shape[0]
    k = len(next(iter(rules.values())))
    probs = np.array([rules[int(v)] for v in own])
    accept = rng.random((n, k)) < probs
    accept[np.arange(n), own] = True  # always accept your own value
    return accept


def generate_population(n_users: int = 2000, male_share: float = 0.75, seed: int = 0) -> Population:
    """Generate a heterosexual Bangalore user base.

    male_share defaults to 0.75, about the 3:1 ratio reported for Indian
    dating apps (see docs/research). v1 models only men seeking women and
    women seeking men; the filters already support any combination.
    """
    rng = np.random.default_rng(seed)
    n = n_users

    gender = (rng.random(n) < male_share).astype(np.int8)
    seeks = (1 - gender).astype(np.int8)
    is_m = gender == MALE

    age = np.where(is_m, rng.normal(28, 4, n), rng.normal(27, 3.5, n))
    age = np.clip(np.round(age), 21, 40).astype(np.int16)
    # Men tend to set younger ranges, women older ones.
    age_min = np.where(is_m, age - rng.integers(4, 8, n), age - rng.integers(0, 3, n))
    age_max = np.where(is_m, age + rng.integers(0, 3, n), age + rng.integers(4, 8, n))
    age_min = np.clip(age_min, 21, 40).astype(np.int16)
    age_max = np.clip(age_max, 21, 45).astype(np.int16)

    centres = np.array(list(BANGALORE_AREAS.values()))
    area = rng.integers(0, len(centres), n)
    lat = centres[area, 0] + rng.normal(0, 0.015, n)
    lon = centres[area, 1] + rng.normal(0, 0.015, n)
    max_km = rng.choice([8, 12, 20, 30], size=n, p=[0.2, 0.35, 0.3, 0.15]).astype(np.float64)

    # Target audience is serious daters, so "figuring_out" is a small minority.
    intent = rng.choice(3, size=n, p=[0.40, 0.50, 0.10]).astype(np.int8)
    accept_intent = _accept_matrix(
        intent,
        {0: [1, 0.7, 0.05], 1: [0.8, 1, 0.4], 2: [0.6, 0.8, 1]},
        rng,
    )

    kids = rng.choice(3, size=n, p=[0.55, 0.15, 0.30]).astype(np.int8)
    accept_kids = _accept_matrix(kids, {0: [1, 0.05, 0.6], 1: [0.05, 1, 0.5], 2: [0.9, 0.7, 1]}, rng)

    smokes = rng.random(n) < np.where(is_m, 0.20, 0.06)
    accept_smoker = smokes | (rng.random(n) < 0.3)
    drinks = rng.random(n) < np.where(is_m, 0.55, 0.40)
    accept_drinker = drinks | (rng.random(n) < 0.5)

    diet = rng.choice(3, size=n, p=[0.30, 0.15, 0.55]).astype(np.int8)
    accept_diet = _accept_matrix(diet, {0: [1, 0.4, 0.3], 1: [1, 1, 0.6], 2: [1, 1, 1]}, rng)

    attractiveness = rng.normal(0, 1, n)
    traits = rng.normal(0, 1, (n, TASTE_DIMS))
    taste = rng.normal(0, 1, (n, TASTE_DIMS)) / np.sqrt(TASTE_DIMS)

    return Population(
        gender=gender,
        seeks=seeks,
        age=age,
        lat=lat,
        lon=lon,
        intent=intent,
        kids=kids,
        smokes=smokes,
        drinks=drinks,
        diet=diet,
        age_min=age_min,
        age_max=age_max,
        max_km=max_km,
        accept_intent=accept_intent,
        accept_kids=accept_kids,
        accept_smoker=accept_smoker,
        accept_drinker=accept_drinker,
        accept_diet=accept_diet,
        hard_intent=rng.random(n) < 0.6,
        hard_kids=rng.random(n) < 0.4,
        hard_smoking=rng.random(n) < 0.3,
        hard_drinking=rng.random(n) < 0.1,
        hard_diet=rng.random(n) < 0.25,
        attractiveness=attractiveness,
        traits=traits,
        taste=taste,
    )
