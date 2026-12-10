# Strategy comparison v0.1 (11 Dec 2026)

Simulated Bangalore city, 4,000 users (about 3 men per woman), 30 days, average of 3 random seeds. Run with:

```bash
python -m unhinged.experiment --users 4000 --days 30 --seeds 0 1 2
```

## Results

| Metric | random | popularity | one_sided | reciprocal | reciprocal_capacity | oracle |
|---|---|---|---|---|---|---|
| Couples who left together | 530 | 458 | 471 | 508 | 534 | 541 |
| % users who found someone | 26.5 | 22.9 | 23.6 | 25.4 | 26.7 | 27.1 |
| % men who found someone | 17.7 | 15.3 | 15.8 | 17.0 | 17.9 | 18.1 |
| % women who found someone | 52.6 | 45.5 | 46.7 | 50.4 | 53.0 | 53.7 |
| % users who gave up | 41.1 | 45.8 | 45.2 | 45.0 | 44.2 | 49.3 |
| Matches | 6,945 | 5,781 | 6,071 | 6,244 | 6,808 | 5,376 |
| Dates | 1,817 | 1,554 | 1,595 | 1,663 | 1,811 | 1,539 |
| % men with 1+ match | 73.1 | 65.6 | 69.4 | 71.0 | 70.0 | 67.0 |
| % women with 1+ match | 98.3 | 98.1 | 98.0 | 98.0 | 98.1 | 98.4 |
| % men with 1+ date | 40.7 | 34.6 | 36.4 | 38.0 | 39.6 | 37.4 |
| Matches per 100 likes | 7.3 | 4.9 | 5.5 | 6.2 | 7.7 | 7.6 |
| Likes expired unseen | 15,514 | 35,658 | 29,033 | 19,345 | 6,864 | 6,393 |
| Gini of likes to men | 0.57 | 0.74 | 0.68 | 0.66 | 0.66 | 0.62 |
| Gini of likes to women | 0.52 | 0.60 | 0.58 | 0.54 | 0.48 | 0.56 |
| Like model AUC (out of sample) | 0.80 | 0.70 | 0.69 | 0.78 | 0.82 | 0.83 |

## What we learned

- **The engagement-style feed is the worst for couples.** Showing everyone the most-liked profiles produced 458 couples, about 14% fewer than random and 14% fewer than reciprocal_capacity. It also wasted 5x more likes (35,658 expired unseen) and concentrated attention most (Gini 0.74 for men).
- **Plain "who will you like" ranking is almost as bad** (471 couples). It points everyone at the same attractive profiles.
- **Adding "will they like you back" helps** (508 couples), and **adding capacity awareness helps most** (534): best matches per 100 likes, 5x fewer wasted likes than popularity, and the most even attention for women.
- **But random is a strong baseline here (530 couples), a statistical tie with reciprocal_capacity at 3 seeds.** Random spreads attention well by accident. So far the gain comes from not over-concentrating attention, not from clever prediction.
- **A perfect like model barely helps (oracle: 541 couples)** and made more people give up (49%): it chased the highest-odds pairs and left lower-odds users starved. Better prediction is not the bottleneck; who gets attention is.
- This matches the research: date chemistry can't be predicted from profiles, so the job is to give everyone fair, mutual, uncongested chances and get them to dates quickly.

## Caveats

- Ground truth is stylised and calibrated to published averages; compare strategies, don't read absolute numbers as forecasts.
- 3 seeds is enough to rank the big gaps (popularity vs the rest), not to separate random from reciprocal_capacity.
- The like model doesn't learn individual taste yet.

## Next experiments

- Exposure floor: guarantee every active user a minimum number of good-odds introductions per week, to cut "gave up".
- Learn from dates: use "date went well" feedback, not just likes, as the training label.
- Collaborative filtering for individual taste, then re-test against the oracle.
- More seeds plus confidence intervals.
