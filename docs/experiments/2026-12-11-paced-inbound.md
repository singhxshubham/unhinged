# Pacing incoming likes (11 Dec 2026)

Question: `paced_busy` paced feeds, but busy users still reviewed incoming likes best first. Does changing the review side close the give-up gap with random?

`paced_inbound` = `paced_busy`, plus a user with a match in the last 7 days (including earlier today) reviews incoming likes in arrival order instead of best first.

Setup: 4,000 users, 30 days, seeds 0 to 9, paired by seed with the same cities as earlier runs. Raw numbers: `data/2026-12-11-paced-inbound-10seeds.json`.

## Result: the first strategy to beat random on both couples and give-ups

| Metric | random | reciprocal_capacity | paced_busy | paced_inbound |
|---|---|---|---|---|
| Couples who left together | 524 | 527 | 538 | **539** |
| % users who gave up | 41.4 | 44.8 | 43.6 | **40.5** |
| % men who gave up | 50.5 | 53.5 | 51.8 | **48.1** |
| % women who gave up | 13.9 | 18.9 | 18.9 | 17.7 |
| Matches per 100 likes | 7.3 | 7.7 | 8.3 | 8.1 |

Paired differences for `paced_inbound`:

| | vs random | vs reciprocal_capacity | vs paced_busy |
|---|---|---|---|
| Couples | **+14.6 ± 9.2** | +11.2 ± 12.9 | +0.9 ± 13.3 |
| % gave up | **-0.9 ± 0.6** | -4.3 ± 0.6 | -3.1 ± 0.8 |
| % men gave up | -2.5 ± 0.7 | -5.4 ± 0.6 | -3.7 ± 1.1 |
| % women gave up | +3.9 ± 0.5 | -1.1 ± 0.8 | -1.1 ± 0.9 |

## What the mechanism actually is

An independent review checked this. Arrival order does **not** hold the best likers back until the user is less tired: the busy window and like expiry are both 7 days, so a like that arrives while someone is busy usually expires before they stop being busy.

What it does: busy users are mostly popular users with long queues. Best-first review kept answering the same top likers; arrival order spreads their few daily reviews across more distinct people (mostly men) and reviews likes before they expire. That's why men's give-ups fall most.

Likes expiring unseen also drop (3,328 vs 15,830 for random), but that alone isn't a win: it partly just means reviews went to older likes, including weaker ones. Couples and give-ups are the measures that count.

## Product takeaway

- Pace both sides. When someone has something going, give them a looser feed, and have them answer likes in the order they arrived rather than only the most attractive ones.
- Women still give up about 4 points more than under random. That's the main open problem.

## Possible refinement

Deadline-aware review: best first among likes about to expire, deferring only those that can outlast the busy window.
