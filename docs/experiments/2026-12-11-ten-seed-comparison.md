# Ten-seed strategy comparison (11 Dec 2026)

Simulated Bangalore city, 4,000 users (about 3 men per woman), 30 days, seeds 0 to 9. Every strategy runs on the same 10 cities with the same random draws, so differences are paired by seed. Raw per-seed numbers are in `data/`.

```bash
python -m unhinged.experiment --users 4000 --days 30 --seeds 0 1 2 3 4 5 6 7 8 9 --jobs 2 --save-json out.json
python -m unhinged.experiment ... --like-model taste --strategies reciprocal_capacity fair_exposure
```

## What we learned

- **Engagement-style ranking costs real couples.** `popularity` (show everyone the most-liked profiles) produced 66 ± 13 fewer couples than random, about 13% fewer, and `one_sided` (show who you're likely to like) 61 ± 11 fewer. Both waste about twice as many likes.
- **Mutual ranking with capacity limits ties random on couples** (+3 ± 11) but halves wasted likes (-8,439 ± 621) and gives the most even attention to women (Gini 0.48 vs 0.52).
- **Every model-based strategy makes more people give up than random** (+3 to +5 points). Random spreads attention by accident; ranking concentrates it on likely pairs and starves the rest. A perfect like model (`oracle`) is the worst at this (+8.1 ± 0.3 points).
- **`fair_exposure` doesn't fix it yet** (44.4% gave up vs 44.8% for reciprocal_capacity). Its interest gate rarely fires for the men who starve, because women are less likely than usual to like them.
- **The taste model is a small, real accuracy gain but no outcome gain.** Paired by seed vs the logistic model:

| Strategy | Couples | % gave up | Like model AUC |
|---|---|---|---|
| reciprocal_capacity | -6.7 ± 7.9 | +0.1 ± 0.5 | +0.005 ± 0.003 |
| fair_exposure | -3.3 ± 12.3 | +0.0 ± 0.7 | +0.004 ± 0.003 |

- **Bottom line:** better prediction is not the bottleneck. Who gets attention, and when, is. The next experiments should work on allocation (guaranteed introductions, how incoming likes are ordered and expire), not on smarter models.

## Logistic like model, all strategies

Like model: `logistic`. Averages over 10 seed(s):

| Metric | random | popularity | one_sided | reciprocal | reciprocal_capacity | fair_exposure | oracle |
|---|---|---|---|---|---|---|---|
| Couples who left together | 524 | 458 | 463 | 497 | 527 | 528 | 532 |
| % users who found someone | 26.2 | 22.9 | 23.1 | 24.9 | 26.4 | 26.4 | 26.6 |
| % men who found someone | 17.5 | 15.3 | 15.4 | 16.6 | 17.6 | 17.6 | 17.8 |
| % women who found someone | 52.4 | 45.8 | 46.3 | 49.7 | 52.7 | 52.8 | 53.3 |
| % users who gave up | 41.4 | 46.6 | 46.3 | 45.2 | 44.8 | 44.4 | 49.5 |
| Matches | 6,935 | 5,689 | 6,083 | 6,300 | 6,851 | 6,871 | 5,406 |
| Dates | 1,800 | 1,520 | 1,586 | 1,669 | 1,819 | 1,838 | 1,532 |
| % men with 1+ match | 73.1 | 65.5 | 69.1 | 70.9 | 69.9 | 70.1 | 66.5 |
| % women with 1+ match | 98.4 | 97.9 | 98.0 | 98.0 | 98.3 | 98.4 | 98.3 |
| % men with 1+ date | 40.2 | 34.3 | 36.2 | 37.6 | 39.1 | 39.3 | 36.8 |
| Matches per 100 likes | 7.3 | 4.8 | 5.5 | 6.2 | 7.7 | 7.7 | 7.7 |
| Likes expired unseen | 15,830 | 35,520 | 29,494 | 20,719 | 7,391 | 7,729 | 6,509 |
| Gini of likes to men | 0.57 | 0.73 | 0.69 | 0.66 | 0.66 | 0.65 | 0.62 |
| Gini of likes to women | 0.52 | 0.60 | 0.58 | 0.54 | 0.48 | 0.48 | 0.56 |
| Like model AUC (out of sample; n/a if unused) | n/a | n/a | 0.79 | 0.78 | 0.76 | 0.76 | n/a |

Headline metrics, mean ± 95% CI over seeds:

| Metric | random | popularity | one_sided | reciprocal | reciprocal_capacity | fair_exposure | oracle |
|---|---|---|---|---|---|---|---|
| Couples who left together | 524 ± 15 | 458 ± 12 | 463 ± 9 | 497 ± 13 | 527 ± 14 | 528 ± 13 | 532 ± 11 |
| % users who gave up | 41.4 ± 0.5 | 46.6 ± 0.9 | 46.3 ± 0.7 | 45.2 ± 0.7 | 44.8 ± 0.6 | 44.4 ± 0.7 | 49.5 ± 0.5 |
| Matches per 100 likes | 7.3 ± 0.1 | 4.8 ± 0.1 | 5.5 ± 0.0 | 6.2 ± 0.1 | 7.7 ± 0.1 | 7.7 ± 0.1 | 7.7 ± 0.1 |
| Likes expired unseen | 15,830 ± 649 | 35,520 ± 1,339 | 29,494 ± 1,135 | 20,719 ± 973 | 7,391 ± 348 | 7,729 ± 416 | 6,509 ± 335 |

Difference vs `random`, paired by seed (mean ± 95% CI). A CI that excludes 0 suggests a real difference; with this many comparisons, expect about 1 in 20 to do so by chance.

| Metric | popularity | one_sided | reciprocal | reciprocal_capacity | fair_exposure | oracle |
|---|---|---|---|---|---|---|
| Couples who left together | -66 ± 13 | -61 ± 11 | -27 ± 13 | 3 ± 11 | 4 ± 13 | 9 ± 15 |
| % users who gave up | 5.2 ± 0.7 | 4.9 ± 0.5 | 3.8 ± 0.6 | 3.5 ± 0.4 | 3.1 ± 0.6 | 8.1 ± 0.3 |
| Matches per 100 likes | -2.5 ± 0.1 | -1.8 ± 0.1 | -1.2 ± 0.1 | 0.4 ± 0.1 | 0.4 ± 0.1 | 0.4 ± 0.1 |
| Likes expired unseen | 19,690 ± 1,294 | 13,664 ± 921 | 4,889 ± 1,050 | -8,439 ± 621 | -8,101 ± 624 | -9,321 ± 767 |


## Caveats

- Ground truth is stylised and calibrated to published averages. Compare strategies; don't read the absolute numbers as forecasts.
- AUC here pools every out-of-sample window and scores new events against the stats as they were when the model was fitted.
- `fair_exposure` was re-run after a review fix and merged into this table; all other strategies come from the same run, and `random` matched exactly across both runs, confirming identical cities.
