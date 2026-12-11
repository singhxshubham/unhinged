# Exposure budget for small pools (11 Dec 2026)

## Why

Even under `paced_inbound`, women gave up about 4 points more than under random. Diagnostics (4,000 users, seed 0):

- Women who gave up had small eligible pools (median 174 eligible men vs 431 for all women).
- In their last 10 days they were shown to men 11.9 times (32.8 under random) and got 2.9 likes (9.1 under random).
- By day 5, 58% of their eligible men had already seen them (30% under random). Mutual ranking used up small pools in the first days; then nobody new was left.

## What

`apply_exposure_budget`: each day a candidate can be shown to at most about 1/`horizon` of the people who could still see them. When the budget is tight, viewers who are currently dry keep the candidate ahead of busy viewers. `paced_pool` = `paced_inbound` + a 25-day horizon.

## Result

10 seeds, 4,000 users, 30 days, paired by seed. Raw numbers in `data/2026-12-11-pool-budget-10seeds.json`.

| Metric | random | paced_inbound | paced_pool (25 days) | horizon 40 |
|---|---|---|---|---|
| Couples who left together | 524 | 539 | 538 | 527 |
| % users who gave up | 41.4 | 40.5 | **36.4** | 35.7 |
| % men who gave up | 50.5 | 48.1 | **44.8** | 44.2 |
| % women who gave up | 13.9 | 17.7 | **11.3** | 10.2 |
| Matches per 100 likes | 7.3 | 8.1 | 9.2 | 10.7 |
| Feed profiles seen per day, men | 3.3 | 3.2 | **2.5** | 2.0 |
| Feed profiles seen per day, women | 4.5 | 4.4 | 4.5 | 4.3 |

`paced_pool` vs random: give-ups -5.0 ± 0.7 points (women -2.6 ± 0.7, men -5.7 ± 0.8), couples +13.6 ± 14.7.
Horizon 40 cuts give-ups slightly more but costs couples (-11 ± 14 vs paced_inbound) and shrinks men's feeds to 2 a day, so 25 is the default.

## The catch, and a control

The budget shrinks men's feeds by about 0.7 profiles a day. Does the gain come just from men seeing fewer women? Control: `paced_inbound` with men's feeds thinned at random by the same amount, no budget (`scripts/thin_men_control.py`, data in `data/2026-12-11-thin-men-control-10seeds.json`).

| vs paced_inbound | thin-men control | paced_pool |
|---|---|---|
| Men's feed views per day | -0.75 | -0.68 |
| % women who gave up | -4.2 ± 0.8 | **-6.5 ± 0.8** |
| % men who gave up | -0.9 ± 0.7 | **-3.3 ± 1.1** |
| Couples | -1.8 ± 13.4 | -1.0 ± 8.4 |

paced_pool minus the control: give-ups -2.4 ± 0.8 (women -2.3 ± 0.9, men -2.4 ± 0.9), couples +0.8 ± 13.8.

- About two-thirds of women's improvement comes from men seeing fewer profiles: fewer likes flooding women.
- The targeted budget adds a real further cut for **both** men and women on top of that.
- Couples don't change; this is about keeping people on the app, which keeps the market alive.

## Caveats for the real product

- The simulator has no "boredom" churn. Men seeing 2.5 profiles a day instead of 3.2 might feel the app is empty and leave; the simulator can't show that. A real launch should test it.
- This is consistent with the research brief: limiting how many people can reach women raises match rates in field studies.
- Known gap (separate fix): a person can still be shown to someone she already passed on; their like is then wasted.
