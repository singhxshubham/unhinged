# Pacing incoming likes (11 Dec 2026)

Question: `paced_busy` paced feeds but busy users still reviewed their incoming likes best first, while tired from recent matches. Does pacing the review side close the give-up gap with random?

`paced_inbound` = `paced_busy`, plus a user with a match in the last 7 days reviews incoming likes oldest first (closest to expiring) instead of best first.

Setup: 4,000 users, 30 days, seeds 0 to 9, paired by seed with the same cities as earlier runs. Raw numbers: `data/2026-12-11-paced-inbound-10seeds.json`.

## Result: matches random on give-ups, keeps the couples gain

| Metric | random | reciprocal_capacity | paced_busy | paced_inbound |
|---|---|---|---|---|
| Couples who left together | 524 | 527 | 538 | **538** |
| % users who gave up | 41.4 | 44.8 | 43.6 | **41.1** |
| % men who gave up | 50.5 | 53.5 | 51.8 | **48.6** |
| % women who gave up | 13.9 | 18.9 | 18.9 | 18.5 |
| Matches per 100 likes | 7.3 | 7.7 | 8.3 | 8.2 |
| Likes expired unseen | 15,830 | 7,391 | 6,098 | **3,265** |

Paired differences for `paced_inbound`:

| | vs random | vs reciprocal_capacity | vs paced_busy |
|---|---|---|---|
| Couples | +13.8 ± 13.0 | +10.4 ± 11.3 | +0.1 ± 10.5 |
| % gave up | -0.3 ± 0.4 | -3.8 ± 0.5 | -2.5 ± 0.7 |
| % men gave up | -2.0 ± 0.5 | -4.9 ± 0.5 | -3.2 ± 0.9 |
| % women gave up | +4.7 ± 0.7 | -0.3 ± 0.7 | -0.3 ± 0.9 |
| Likes expired unseen | -12,565 ± 673 | -4,126 ± 252 | -2,832 ± 479 |

- First strategy to match random on give-ups while forming more couples.
- Men give up less than under random. Likes expiring unseen drop 80% vs random.
- Women still give up about 5 points more than under random. That gap is now the main open problem.

## Product takeaway

Pace both sides: when someone has something going, give them a looser feed and let them clear older likes first. Their best options wait a few days instead of getting a tired "no".
