# Unhinged: project brief

A dating app for India that aims to beat Hinge by getting people to real dates, not by keeping them swiping.

## Mission (decided by Shubham, Dec 2026)

- Success = people leave the app together and live happily ever after. Every design choice is judged against that, not time on app or revenue per user.
- Break the incumbent money game: their revenue comes from keeping people searching and paying for visibility, not from couples forming.
- Launch: Bangalore first.
- Audience: young people who want something serious (long-term or marriage-minded), not casual.

## Status

- Research phase done. Full report: `docs/research/dating-app-algorithms-report.md`. Source notes: `docs/research/notes/`.
- Building v0.1: matching engine plus a simulated Bangalore market in Python (`src/unhinged/`), to compare ranking strategies before building app screens.
- Key findings (`docs/experiments/`): engagement-style ranking costs about 13% of couples; better prediction isn't the bottleneck, attention allocation is.
- Current best strategy: `paced_pool` (mutual ranking + pacing busy users + daily exposure budget). Vs random: +16 ± 13 couples, 3.3 points fewer people giving up, better for both men and women. Caveats: men see about 2.5 profiles a day instead of 3.2 and boredom churn isn't simulated; the simulated city is small (pools run out within a month).
- Workflow: feature branches, independent review before each PR, Shubham reviews and merges.

## What the research says (read the report for sources)

- Incumbents run three stages: mutual hard filters, a model predicting who likes whom, then per-screen ordering rules.
- Nobody can predict pair chemistry from sign-up data. Useful signals are dealbreakers, behaviour (likes, skips, replies) and post-date feedback.
- No evidence apps hide known best matches. Well evidenced: they sell visibility and queue position, and report payers and revenue, not dates.
- India's core problem is roughly 3 men per woman. Capacity-aware, mutual, small daily sets and limiting who can reach women raise match rates in field studies.

## Design principles (from the research, not yet decided as final)

- Rank on mutual interest: predict P(A likes B) and P(B likes A) separately and penalise imbalance.
- Cap exposure of users with many pending likes or open chats; show inbound likers first.
- North-star metric: dates that both people confirm happened, tracked by gender and popularity decile.
- Don't sell queue position. Prefer charging for outcomes or capacity.
- Verification at sign-up; strictly 18+.
- Build for India's DPDP Act from day one (itemised consent, erasure, breach reporting). No caste field.

## Open decisions

- MVP feature set (current step: matching engine plus market simulator in Python, before any app screens)
- Tech stack (mobile vs web first, backend, data pipeline)
- Business model and pricing

## Conventions

- Writing style: short bullets, no em dashes, plain human wording.
