"""Generates the verification plan, project plan and risk register (numbers are computed here)."""
RATE = 3000  # KZT per hour, planning assumption

tasks = [  # name, sprint, owner, optimistic, likely, pessimistic (hours), depends on
 ("T1 Requirements, design, plan", "S1", "Both", 16, 22, 32, "-"),
 ("T2 Booking core and tests", "S1", "Alikhan", 6, 10, 16, "T1"),
 ("T3 Screens for core scenario", "S2", "Azamat", 12, 18, 28, "T1"),
 ("T4 API and database for core", "S2", "Alikhan", 10, 14, 24, "T2"),
 ("T5 Admin schedule and walk-in", "S3", "Azamat", 8, 12, 18, "T4"),
 ("T6 SMS login and messages", "S3", "Azamat", 8, 12, 20, "T4"),
 ("T7 Payment, cancel, refund", "S3", "Alikhan", 14, 20, 34, "T4"),
 ("T8 Blocks, technician, reminders, report", "S4", "Both", 14, 20, 30, "T5, T6"),
 ("T9 Security and deployment in KZ", "S4", "Alikhan", 8, 12, 22, "T4"),
 ("T10 Tests: load, usability, security", "S5", "Both", 10, 16, 24, "T7, T8, T9"),
 ("T11 Final report and defence practice", "S5", "Both", 12, 16, 22, "T10"),
]
pert = lambda o, m, p: (o + 4 * m + p) / 6
total = sum(pert(*t[3:6]) for t in tasks)
CAP = 2 * 18 * 7

risks = [  # id, description, probability, impact 1-5, cost KZT, basis of cost, owner, response
 ("R-01", "Two people book one time on the real database (PostgreSQL)", .20, 5, 60000, "20 h rework", "Alikhan", "Mitigate: unique key, race test on PostgreSQL in S2"),
 ("R-02", "No access to payment sandbox in time", .50, 4, 36000, "12 h rework", "Alikhan", "Mitigate: ask in S2; use a mock and paid-at-center (FR-18)"),
 ("R-03", "SMS gateway is unavailable or slow", .30, 3, 24000, "8 h backup provider", "Azamat", "Mitigate: retry queue, admin calls the customer"),
 ("R-04", "Plan is too big for two students", .40, 4, 90000, "30 extra hours", "Azamat", "Mitigate: cut Should items (FR-09, 12, 15, 19) first"),
 ("R-05", "Job time is longer than the duration table", .60, 3, 30000, "10 h changes", "Azamat", "Mitigate: agree table with a technician, add buffer"),
 ("R-06", "Personal data leak or legal non-compliance", .10, 5, 150000, "50 h fix, fines not included", "Alikhan", "Avoid: test data only; no secrets in repository"),
 ("R-07", "Financial: hosting costs more than budget", .25, 2, 45000, "3 months x 15 000 extra", "Alikhan", "Mitigate: cost alert, smallest server"),
 ("R-08", "Financial: SMS spam through login form raises the bill", .30, 3, 20000, "1 000 SMS x 20", "Azamat", "Mitigate: limit codes per phone and IP"),
 ("R-09", "Financial: refunds and payment fees reduce shop income", .40, 2, 30000, "example: 750 refunds x 40 fee", "Alikhan", "Accept and monitor; confirm fees with provider"),
 ("R-11", "Load targets (NFR-01, 02) come from estimates and may be wrong or not reached", .30, 3, 30000, "10 h tuning", "Alikhan", "Mitigate: load test at 2x expected peak; collect real booking counts"),
 ("R-10", "Center does not give real data for the baseline", .50, 3, 18000, "6 h own measurement", "Azamat", "Mitigate: timed simulation of phone booking"),
]

v = """# Verification and evaluation plan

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
"""
open("07_verify.md", "w").write(v)

ux = """# UX prototype

The mockups are drafts with demo data. Prices and addresses are examples.

![](mockups/mockups.png)

| Screen | Scenario | Requirements |
|---|---|---|
| 1 | Customer chooses center and service | FR-02, 03 |
| 2 | Customer enters car data and chooses time | FR-04, 16 |
| 3 | Time is held, customer pays deposit | FR-06, 07, 10 |
| 4 | Administrator sees the day and adds a walk-in | FR-13, 14, 20 |

## API examples (implemented in the proof of concept)

| Request | Answer |
|---|---|
| GET /slots?bay_id=1&date=2027-04-10&service=tire_fitting&car_class=small | 200 {"slots": ["09:00", "09:10", ...]} |
| POST /bookings {"bay_id": 1, "starts_at": "2027-04-10T10:00", "service": "tire_fitting", "car_class": "small", "wheel_size": 14, "plate": "123ABC01"} | 201 {"booking_id": "...", "status": "held"} |
| The same POST again | 409 {"error": "Slot already taken"} |
"""
open("06_ux.md", "w").write(ux)

p = ["# Project plan", "",
 "**Assumptions (please check):** the course has 10 weeks; we are in week 4; each student has about 18 hours per week. Effort uses three-point estimation: E = (O + 4M + P) / 6.", "",
 "## Effort estimate", "",
 "| Task | Sprint | Owner | O | M | P | E (hours) | Depends on |", "|---|---|---|---|---|---|---|---|"]
p += [f"| {n} | {s} | {w} | {o} | {m} | {pe} | {pert(o,m,pe):.1f} | {d} |" for n,s,w,o,m,pe,d in tasks]
p += ["", f"Total expected effort: **{total:.0f} hours**. Capacity for weeks 4-10: 2 x 18 x 7 = **{CAP} hours**. Reserve: **{CAP-total:.0f} hours ({(CAP-total)/CAP:.0%})**. Labour value at {RATE:,} KZT per hour (assumption): about {total*RATE:,.0f} KZT.", "",
 "## Schedule, sprints and milestones", "",
 "| Sprint | Weeks | Sprint goal | Milestone | E (hours) |", "|---|---|---|---|---|"]
for s, wk, goal, ms in [("S1","4","Specification, design, proof of concept","M1: PA2, tag pa2"),
    ("S2","5","One booking scenario from screen to database","M2: midterm demo, tag mtr"),
    ("S3","6-7","Login, payment sandbox, cancel, admin schedule","M3: all main flows"),
    ("S4","8-9","Remaining features, security, deployment","M4: feature freeze"),
    ("S5","10","Tests and final report","M5: final defence")]:
    p.append(f"| {s} | {wk} | {goal} | {ms} | {sum(pert(*t[3:6]) for t in tasks if t[1]==s):.0f} |")
p += ["", "**External dependencies:** payment sandbox access, SMS provider test account, map service key, cloud server in Kazakhstan, supervisor review.", "",
 "**Critical chain:** T1, T2, T4, T7, T10, T11. A delay here moves the final date.", "",
 "**Week load:** S2 and S5 are one-week sprints with 34 and 33 hours, close to the limit of 36 hours. S2 also has the midterm, so screen work should start in S1."]
open("08_plan.md", "w").write("\n".join(p) + "\n")

r = ["# Risk register", "",
 "Probability (P) and costs are our estimates, not measured data. Impact (I): 1 = very low, 5 = very high. Score = P level x I, where P level is 1 (up to 20%), 2 (21-40%), 3 (41-60%). Cost is the estimated loss if the risk happens. EMV = P x cost.", "",
 "| ID | Risk | P / I / score | Cost, KZT (basis) | EMV, KZT | Owner | Response |", "|---|---|---|---|---|---|---|"]
emv = 0
for i,d,pr,im,c,b,o,resp in risks:
    lvl = 1 if pr <= .2 else 2 if pr <= .4 else 3
    emv += pr*c
    r.append(f"| {i} | {d} | {pr:.0%} / {im} / {lvl*im} | {c:,} ({b}) | {pr*c:,.0f} | {o} | {resp} |")
r += ["", f"Total expected monetary value: **{emv:,.0f} KZT** (about {emv/RATE:.0f} hours). The effort reserve is {CAP-total:.0f} hours.", "",
 "**Top risks:** R-02 (score 12), R-05 and R-10 (9) and R-04 (8). We check them every week.", "",
 "R-11, R-03 and R-05 continue RISK-02, RISK-03 and RISK-04 of Assignment 1. The old RISK-01 (prepayment conflict) is handled by the 20% refundable deposit (FR-07, FR-17)."]
open("09_risks.md", "w").write("\n".join(r) + "\n")
print(total, CAP, emv, {s: round(sum(pert(*t[3:6]) for t in tasks if t[1]==s),1) for s in ["S1","S2","S3","S4","S5"]})
