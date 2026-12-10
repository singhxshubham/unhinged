# Guaranteed introductions (11 Dec 2026)

Question: the ten-seed comparison found every model-based strategy makes 3 to 5 points more users give up than random. Does guaranteeing starved users one good introduction a day fix that?

Setup: 4,000 users, 30 days, seeds 0 to 9, paired by seed. `intro_floor` = `reciprocal_capacity` plus one reserved feed slot a day for each user with 3+ active days without a match, in the feed of the free viewer with the best mutual score who is more likely than usual to like them. Raw numbers: `data/2026-12-11-intro-floor-10seeds.json`.

## Result: no effect on give-ups

| Metric | random | reciprocal_capacity | intro_floor | intro_floor minus reciprocal_capacity |
|---|---|---|---|---|
| Couples who left together | 524 | 527 | 526 | -1.5 ± 15.8 |
| % users who gave up | 41.4 | 44.8 | 45.0 | +0.2 ± 0.4 |
| % men who gave up | 50.5 | 53.5 | 53.7 | +0.2 ± 0.5 |
| % women who gave up | 13.9 | 18.9 | 18.9 | +0.1 ± 0.7 |
| Guaranteed introductions | | | 5,795 | |
| Introductions liked | | | 994 | |

The introductions happen and about 17% get liked, but give-ups don't move.

## Why: the problem is timing, not starvation

The split by gender shows ranking hurts women most (18.9% give up vs 13.9% under random). Women's matches by week, seed 0:

| | Week 1 | Week 2 | Week 3 | Week 4 |
|---|---|---|---|---|
| random | 3,702 | 1,798 | 1,010 | 489 |
| reciprocal_capacity | 4,303 | 1,691 | 694 | 243 |

- Mutual ranking shows women their best options first, so matches are front-loaded and dry up.
- Women who gave up under reciprocal_capacity had 5.5 matches each on average; only 7% had none. They weren't starved, they ran out of good options.
- Couples end up the same, but women leaving early shrinks the market for everyone, which plausibly explains part of the men's higher give-up rate too.

## Next

Test pacing: spread good introductions over time instead of front-loading them.
