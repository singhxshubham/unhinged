# Exposure budget for small pools (11 Dec 2026)

## Why

Even under `paced_inbound`, women gave up about 4 points more than under random. Diagnostics (4,000 users, seed 0):

- Women who gave up had small eligible pools (median 174 eligible men vs 431 for all women).
- In their last 10 days they were shown to men 11.9 times (32.8 under random) and got 2.9 likes (9.1 under random).
- By day 5, 58% of their eligible men had already seen them (30% under random). Mutual ranking used up small pools in the first days; then nobody new was left.

## What

`apply_exposure_budget`: each day a candidate can be shown to at most about 1/`horizon` of the people who could still see them. When the budget is tight, viewers who are currently dry keep the candidate ahead of busy viewers. `paced_pool` = `paced_inbound` + a 25-day horizon.

## Result

10 seeds, 4,000 users, 30 days, paired by seed. Raw numbers in `data/2026-12-11-pool-budget-10seeds.json` (final code, after both review rounds).

| Metric | random | paced_inbound | paced_pool |
|---|---|---|---|
| Couples who left together | 524 | 539 | **540** |
| % users who gave up | 41.4 | 40.5 | **38.1** |
| % men who gave up | 50.5 | 48.1 | **46.7** |
| % women who gave up | 13.9 | 17.7 | **12.0** |
| Matches per 100 likes | 7.3 | 8.1 | **9.4** |
| Feed profiles seen per day, men | 3.3 | 3.2 | 2.5 |
| Feed profiles seen per day, women | 4.5 | 4.4 | 4.4 |
| % active days with an empty feed, men | 33.4 | 35.3 | 34.2 |
| % active days with an empty feed, women | 10.3 | 11.3 | 8.2 |

`paced_pool` vs random, paired: couples **+16.1 ± 12.6**, give-ups **-3.3 ± 0.2** (women -1.8 ± 0.4, men -3.8 ± 0.3). It is the first strategy that beats random on couples and on give-ups for both genders.

An earlier, unfixed version of the budget looked better on paper (women 11.3%, overall 36.4%) but the review showed it wasn't enforcing the budget and handed scarce slots to busy viewers' random picks; those numbers are not used.

Horizon: 25 days. A 40-day horizon (tested on the unfixed version) shrank men's feeds to 2 a day and cost couples, so it wasn't pursued.

## The catch, and a control

The budget shrinks men's feeds by about 0.7 profiles a day. Does the gain come just from men seeing fewer women? Control: `paced_inbound` with men's feeds thinned at random by a matched amount, no budget (`scripts/thin_men_control.py`, data in `data/2026-12-11-thin-men-control-10seeds.json`).

| vs paced_inbound | thin-men control | paced_pool |
|---|---|---|
| Men's feed views per day | -0.75 | -0.70 |
| % users who gave up | -1.7 ± 0.6 | **-2.4 ± 0.6** |
| % women who gave up | -4.2 ± 0.8 | **-5.7 ± 0.3** |
| % men who gave up | -0.9 ± 0.7 | -1.4 ± 0.7 |
| Couples | -1.8 ± 13.4 | +1.5 ± 8.5 |

paced_pool minus the control: women's give-ups -1.5 ± 0.7, overall -0.7 ± 0.5, men -0.5 ± 0.5 (not significant), couples +3.3 ± 10.9.

- Most of the improvement over paced_inbound comes from men seeing fewer profiles, so women are flooded with fewer likes.
- Targeting the budget at small pools adds a smaller but real cut for women on top.
- Practical reading: cap how many people can reach someone each day, and spend that cap on the people with the fewest options first.

## Caveats for the real product

- The simulator has no "boredom" churn. Men seeing 2.5 profiles a day instead of 3.2 might feel the app is empty and leave; the simulator can't show that. A real launch should test it.
- The simulated city is small: about a third of men's active days end with an empty feed under every strategy, random included, because each man has only about 130 eligible women and sees 5 a day. In a real city pools are bigger, so exposure caps would bind differently. Re-run at larger scale before trusting absolute numbers.
- Consistent with the research brief: limiting how many people can reach women raises match rates in field studies.
- Known gap (separate fix): a person can still be shown to someone she already passed on; their like is then wasted.
