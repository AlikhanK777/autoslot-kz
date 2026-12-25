# Project plan

**Assumptions (please check):** the course has 10 weeks; we are in week 4; each student has about 18 hours per week. Effort uses three-point estimation: E = (O + 4M + P) / 6.

## Effort estimate

| Task | Sprint | Owner | O | M | P | E (hours) | Depends on |
|---|---|---|---|---|---|---|---|
| T1 Requirements, design, plan | S1 | Both | 16 | 22 | 32 | 22.7 | - |
| T2 Booking core and tests | S1 | Alikhan | 6 | 10 | 16 | 10.3 | T1 |
| T3 Screens for core scenario | S2 | Azamat | 12 | 18 | 28 | 18.7 | T1 |
| T4 API and database for core | S2 | Alikhan | 10 | 14 | 24 | 15.0 | T2 |
| T5 Admin schedule and walk-in | S3 | Azamat | 8 | 12 | 18 | 12.3 | T4 |
| T6 SMS login and messages | S3 | Azamat | 8 | 12 | 20 | 12.7 | T4 |
| T7 Payment, cancel, refund | S3 | Alikhan | 14 | 20 | 34 | 21.3 | T4 |
| T8 Blocks, technician, reminders, report | S4 | Both | 14 | 20 | 30 | 20.7 | T5, T6 |
| T9 Security and deployment in KZ | S4 | Alikhan | 8 | 12 | 22 | 13.0 | T4 |
| T10 Tests: load, usability, security | S5 | Both | 10 | 16 | 24 | 16.3 | T7, T8, T9 |
| T11 Final report and defence practice | S5 | Both | 12 | 16 | 22 | 16.3 | T10 |

Total expected effort: **179 hours**. Capacity for weeks 4-10: 2 x 18 x 7 = **252 hours**. Reserve: **73 hours (29%)**. Labour value at 3,000 KZT per hour (assumption): about 538,000 KZT.

## Schedule, sprints and milestones

| Sprint | Weeks | Sprint goal | Milestone | E (hours) |
|---|---|---|---|---|
| S1 | 4 | Specification, design, proof of concept | M1: PA2, tag pa2 | 33 |
| S2 | 5 | One booking scenario from screen to database | M2: midterm demo, tag mtr | 34 |
| S3 | 6-7 | Login, payment sandbox, cancel, admin schedule | M3: all main flows | 46 |
| S4 | 8-9 | Remaining features, security, deployment | M4: feature freeze | 34 |
| S5 | 10 | Tests and final report | M5: final defence | 33 |

**External dependencies:** payment sandbox access, SMS provider test account, map service key, cloud server in Kazakhstan, supervisor review.

**Critical chain:** T1, T2, T4, T7, T10, T11. A delay here moves the final date.

**Week load:** S2 and S5 are one-week sprints with 34 and 33 hours, close to the limit of 36 hours. S2 also has the midterm, so screen work should start in S1.
