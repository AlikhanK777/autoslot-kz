# Verification and evaluation plan

**Project aim:** a driver books a time quickly, one time is never booked twice, and the center has a clear schedule.

## Baseline

The baseline is the current manual process: phone or WhatsApp and a paper notebook. We will measure it **before** the experiments. The numbers in Assignment 1 (25% no-shows, 1-2 hour lines) come from simulated interviews. They are assumptions, not measured data.

| Metric | How and when we measure | Baseline | Target |
|---|---|---|---|
| Time to make one booking | 10 test users, stopwatch | Phone booking, same users, measured in S3 | 8 of 10 in 90 s or less |
| Double bookings | NT-04 race test (system) | Simulation: 20 phone and message requests written in a notebook, measured in S3 | 0 |
| Time for admin to add walk-in | 3 users as admin, stopwatch | Writing in notebook, measured in S3 | 30 s or less |
| Search time (95th percentile) | k6, 2,000 virtual users, test server, 10,000 test bookings | No online search today | 1.5 s or less |
| No-show share | Pilot, at least 2 weeks | Center records, if a center agrees | 10% or less (business goal; may not be measurable during the course) |

## Test levels

| Level | Scope | Tool | When |
|---|---|---|---|
| Unit and integration | Booking rules, API | pytest | every change, from S1 |
| Acceptance | AT-01 to AT-20 | pytest and manual checklist | end of each sprint |
| Load | NT-01, NT-02 | k6 | S5 |
| Data integrity | NT-04 | pytest, race script | S1 (SQLite), S2 (PostgreSQL) |
| Security, hosting, usability | NT-05, 06, 08 | TLS scan, checklist | S4-S5 |
| Operation | NT-03, NT-07 | uptime monitor, staging | S5 |

## Proof of concept result

The riskiest part is double booking. On 25.12.2026, 11 automated tests passed. The script scripts/race_10000.py made 10,000 attempts for one time with 100 threads: **1 booking created, 9,999 "slot taken", 0 errors, 3.2 s**. Limits: one computer with 2 CPU cores, one process, SQLite, no network. This is not yet proof for 10,000 real users.

**How to run:** pip install -r requirements.txt, then python -m pytest -q and python scripts/race_10000.py. API: python -m autoslot.api.
