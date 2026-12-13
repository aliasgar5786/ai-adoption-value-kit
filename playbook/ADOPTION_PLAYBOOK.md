# Adoption playbook for an enterprise AI product

How a customer success team takes an account from signed to renewing on value. The health score in this repo feeds steps 3 and 4.

## 1. Onboarding milestones (weeks 0 to 6)

| Week | Milestone | Ready when |
|---|---|---|
| 0 | Kickoff | Executive sponsor named; one outcome metric chosen with today's baseline |
| 1 | Admin setup | SSO, data connections and permissions done; pilot group of 10 to 30 named |
| 2 | First use case live | Pilot group uses it weekly; 3 example prompts or skills saved for their work |
| 4 | Second use case | At least one use case beyond summarizing (drafting, search, analytics, an agent workflow) |
| 6 | First value check | Outcome metric re-measured against the baseline; result shared with the sponsor |

Re-onboarding uses the same table when the sponsor or the main team changes.

## 2. Workflow lab (the "innovation day")

Half a day with one team. Map one recurring workflow step by step, mark where AI could draft, check or decide, build one working version live, and agree who owns it after the session. Output: one use case in production within two weeks, with its baseline.

## 3. Adoption Value Review (monthly for top accounts, quarterly for the rest)

`python -m adoptkit.review --week N` writes one page per account: health score, what drives it, recommended plays, and two things to agree with the customer. The CSM edits it before the meeting; numbers are never sent raw.

Agenda (30 minutes): value against the baseline (10), what is working and who the champions are (5), what is stuck (10), next step and next review date (5).

## 4. Plays by pattern

| Pattern | What it looks like | Play |
|---|---|---|
| Busy but shallow | Many seats active, one shallow use case | Workflow lab to add a higher-value use case; stop reporting logins as success |
| Small but deep | Few seats, several use cases, agent workflows | Make power users champions; expand to neighbouring teams |
| Fading | Usage down over 6 weeks, sponsor quiet | Re-onboarding within the month; find what changed |
| Late bloomer | Slow start, rising usage | Protect it: no price or scope pressure until the first value check |
| High support load | 2+ tickets a week | Fix with support before any expansion talk |

## 5. Equip the field

Each quarter: one page per new product capability with the use case, the customer type it fits, a 3-step demo and one proof point with a number. Train CSMs in a 30-minute session and keep the pages in one library.
