# Unhinged: project brief

A dating app for India that aims to beat Hinge by getting people to real dates, not by keeping them swiping.

## Status

- Research phase done. Full report: `docs/research/dating-app-algorithms-report.md`. Source notes: `docs/research/notes/`.
- No code yet. MVP scope, tech stack and launch city are still open decisions (see below).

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

- Launch city and first user group
- MVP feature set
- Tech stack (mobile vs web first, backend, data pipeline)
- Business model and pricing

## Conventions

- Writing style: short bullets, no em dashes, plain human wording.
