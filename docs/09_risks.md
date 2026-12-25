# Risk register

Probability (P) and costs are our estimates, not measured data. Impact (I): 1 = very low, 5 = very high. Score = P level x I, where P level is 1 (up to 20%), 2 (21-40%), 3 (41-60%). Cost is the estimated loss if the risk happens. EMV = P x cost.

| ID | Risk | P / I / score | Cost, KZT (basis) | EMV, KZT | Owner | Response |
|---|---|---|---|---|---|---|
| R-01 | Two people book one time on the real database (PostgreSQL) | 20% / 5 / 5 | 60,000 (20 h rework) | 12,000 | Alikhan | Mitigate: unique key, race test on PostgreSQL in S2 |
| R-02 | No access to payment sandbox in time | 50% / 4 / 12 | 36,000 (12 h rework) | 18,000 | Alikhan | Mitigate: ask in S2; use a mock and paid-at-center (FR-18) |
| R-03 | SMS gateway is unavailable or slow | 30% / 3 / 6 | 24,000 (8 h backup provider) | 7,200 | Azamat | Mitigate: retry queue, admin calls the customer |
| R-04 | Plan is too big for two students | 40% / 4 / 8 | 90,000 (30 extra hours) | 36,000 | Azamat | Mitigate: cut Should items (FR-09, 12, 15, 19) first |
| R-05 | Job time is longer than the duration table | 60% / 3 / 9 | 30,000 (10 h changes) | 18,000 | Azamat | Mitigate: agree table with a technician, add buffer |
| R-06 | Personal data leak or legal non-compliance | 10% / 5 / 5 | 150,000 (50 h fix, fines not included) | 15,000 | Alikhan | Avoid: test data only; no secrets in repository |
| R-07 | Financial: hosting costs more than budget | 25% / 2 / 4 | 45,000 (3 months x 15 000 extra) | 11,250 | Alikhan | Mitigate: cost alert, smallest server |
| R-08 | Financial: SMS spam through login form raises the bill | 30% / 3 / 6 | 20,000 (1 000 SMS x 20) | 6,000 | Azamat | Mitigate: limit codes per phone and IP |
| R-09 | Financial: refunds and payment fees reduce shop income | 40% / 2 / 4 | 30,000 (example: 750 refunds x 40 fee) | 12,000 | Alikhan | Accept and monitor; confirm fees with provider |
| R-11 | Load targets (NFR-01, 02) come from estimates and may be wrong or not reached | 30% / 3 / 6 | 30,000 (10 h tuning) | 9,000 | Alikhan | Mitigate: load test at 2x expected peak; collect real booking counts |
| R-10 | Center does not give real data for the baseline | 50% / 3 / 9 | 18,000 (6 h own measurement) | 9,000 | Azamat | Mitigate: timed simulation of phone booking |

Total expected monetary value: **153,450 KZT** (about 51 hours). The effort reserve is 73 hours.

**Top risks:** R-02 (score 12), R-05 and R-10 (9) and R-04 (8). We check them every week.

R-11, R-03 and R-05 continue RISK-02, RISK-03 and RISK-04 of Assignment 1. The old RISK-01 (prepayment conflict) is handled by the 20% refundable deposit (FR-07, FR-17).
