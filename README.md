# unhinged

A dating app for Bangalore built around one goal: people leave the app together.

Incumbent apps earn more the longer people keep searching and paying for visibility. This project designs the matching the other way round, and tests every idea on a simulated city before it touches real users.

## What's here

- `docs/research/`: research on how Hinge, Tinder and Bumble actually match people, what paid features do, and what predicts compatibility. Start with `dating-app-algorithms-report.md`.
- `src/unhinged/`: v0.1 matching engine and market simulator (Python, numpy only).
- `docs/experiments/`: results of strategy comparisons.

## How the engine works

1. **Mutual hard filters** (`filters.py`): age, distance, and any preference a user marks as a dealbreaker (intent, kids, smoking, drinking, diet). Both people must pass each other's filters.
2. **Like model** (`predictor.py`): estimates P(A likes B) from logged likes and passes, using only data a real app would have. `logistic` uses profile and popularity features; `taste` adds learned per-user taste factors (collaborative filtering) with shrinkage for new users. Pick with `--like-model`.
3. **Ranking strategies** (`strategies.py`): decide who each user sees each day and the order they review incoming likes.

| Strategy | Idea |
|---|---|
| `random` | Baseline |
| `popularity` | Show the most-liked profiles to everyone (the engagement trap) |
| `one_sided` | Show who you're likely to like |
| `reciprocal` | Show who you'll like AND who'll like you back |
| `reciprocal_capacity` | Reciprocal, plus don't pile more likes on people who can't review them |
| `fair_exposure` | reciprocal_capacity, plus a lift for users going days without a match, where the viewer is likely to be into them |
| `intro_floor` | One guaranteed introduction a day for starved users (no effect; kept for the record) |
| `paced_mix` / `paced_busy` | Pacing: random slots / a looser feed for people with a recent match |
| `paced_inbound` | paced_busy, plus busy users answer likes in arrival order |
| `paced_pool` | **Current best.** paced_inbound plus a daily exposure budget so small pools last |
| `oracle` | Simulation-only ceiling: reciprocal_capacity with the true odds |

## The simulator

`simulation.py` runs a city day by day:

- Users get a small daily feed and like or pass (hidden ground truth decides, using looks and taste the engine never sees).
- Likes queue up for the other person, who reviews a few per day. Unreviewed likes expire after 7 days.
- Mutual likes become matches, some matches become dates, and good dates mean both people leave the app together.
- Users who go 10 days without a match may give up.
- Defaults reflect the research: about 3 men per woman, men liking about 45% of profiles and women about 15%.

The headline metric is **couples who left together**, plus how fairly attention is spread (Gini) and how many likes were wasted unseen.

## Quickstart

```bash
pip install -e ".[dev]"
pytest
python -m unhinged.experiment --users 4000 --days 30 --seeds 0 1 2 3 4 5 6 7 8 9 --jobs 2
```

A 4,000-user, 30-day run takes about 20 seconds per strategy per seed. `--jobs` runs seeds in parallel, but each job needs about 1 GB at 4,000 users (growing with the square of the user count), and on a 2-core machine the speed-up is modest. The report shows 95% confidence intervals and each strategy's difference from `--baseline` (default `random`), paired by seed. `--save-json` keeps the raw per-seed numbers.

## Limits of v0.1

- The like model doesn't use photo or prompt content. In this simulator better prediction barely changes outcomes anyway; attention allocation matters more (see `docs/experiments/`).
- Ground truth is a stylised model calibrated to published averages, not real user data. Use it to compare strategies, not to forecast real numbers.
- Only men seeking women and women seeking men are simulated; the filters already support any combination.
