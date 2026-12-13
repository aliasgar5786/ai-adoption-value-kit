# Results

## Results in plain English

- **Headline:** at week 13, the health score spotted which customer accounts would not renew with **0.91** accuracy (AUC, where 0.5 is a coin flip), catching 27 of 42 at-risk accounts and 70% of the revenue at risk.
- **What it means:** measuring how deeply teams use the AI (use cases, depth, trend) warns customer success months earlier than counting logins.
- **Compared with:** seat utilization, the usual metric, scored **0.30**: no better than chance.
- **Caveat:** synthetic accounts; the stage labels were poorly calibrated and the README says so instead of retuning them.

Detailed tables follow.

---

120 synthetic accounts, 42 did not renew at week 26. Higher score should mean more likely to renew. AUC 0.5 = coin flip, 1.0 = perfect ranking. 95% bootstrap intervals.

| Week scored | Signal | AUC (renewal) | Churned accounts in the flagged bottom 25% | Churned ARR caught |
|---|---|---|---|---|
| 8 | Seat utilization (WAU / seats) | 0.27 (0.19 to 0.37) | 4/42 | 12% |
| 8 | Health score (config.yaml) | 0.85 (0.78 to 0.91) | 20/42 | 56% |
| 13 | Seat utilization (WAU / seats) | 0.30 (0.21 to 0.40) | 4/42 | 7% |
| 13 | Health score (config.yaml) | 0.91 (0.85 to 0.96) | 27/42 | 70% |
| 20 | Seat utilization (WAU / seats) | 0.36 (0.25 to 0.46) | 7/42 | 14% |
| 20 | Health score (config.yaml) | 0.87 (0.80 to 0.94) | 27/42 | 70% |

## The traps, at week 13

Median rank among 120 accounts (1 = lowest, most at risk) by hidden account type:

| Account type (hidden from the scorer) | Accounts | Renewed | Seat utilization rank | Health score rank |
|---|---|---|---|---|
| busy_shelfware | 19 | 1 | 111 | 12 |
| fading | 14 | 3 | 67 | 27 |
| small_but_deep | 20 | 20 | 11 | 64 |
| late_bloomer | 18 | 13 | 31 | 87 |
| steady | 28 | 20 | 56 | 55 |
| strong | 21 | 21 | 91 | 110 |

## Stage calibration, week 20

| Stage | Accounts | Renewed |
|---|---|---|
| At risk | 5 | 0/5 |
| Adopting | 28 | 4/28 |
| Expanding | 87 | 74/87 |
