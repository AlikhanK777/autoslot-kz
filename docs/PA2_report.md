# PA2. Project Plan, Requirements and Design

**AutoSlot KZ: online booking for tire fitting and car wash in Astana**

Alikhan Kenzhebek, Azamat Oralkhan. Group SE-2408

This file is a text copy of [AutoSlotKZ_PA2.docx](AutoSlotKZ_PA2.docx).

# Introduction

AutoSlot KZ is an online booking system for tire fitting, wheel balancing, tire storage and car wash in Astana. A driver chooses a service center, a service and a free time. The service center gets a clear schedule.

This package is based on Assignment 1 (APO 3215, Software Architecture) \[1\], written by Alikhan Kenzhebek and Aizat Kydyrkan. Azamat Oralkhan is Alikhan’s teammate in this Capstone project. We updated the requirements and added design, plan, risks and a proof of concept.

| Student           | Main responsibility (proposed)                        |
|-------------------|-------------------------------------------------------|
| Alikhan Kenzhebek | Backend, database, booking logic, payment, deployment |
| Azamat Oralkhan   | User screens, admin screens, SMS, usability tests     |

Both students review each other’s pull requests.

**Similar solution.** The TirePro website (tirepro.kz) has online booking for service \[2\]. Its booking page shows four steps: service, parameters, date and time, contact data. From our screenshots, step 2 asks for vehicle type, tire diameter and profile, number of tires and tire storage, and shows the price. Step 3 shows a calendar, two service posts and free times. Step 4 asks for full name, phone number and plate number. AutoSlot KZ uses a similar step order, but it has its own design, works for booking only and does not sell tires.

# Requirements specification (SRS)

## Scope and users

In scope: booking, shop schedule, online prepayment, SMS messages, owner reports. Out of scope: selling tires and parts, repair and diagnostics, bonus programs, accounting.

Users: Customer (driver), Technician, Branch Administrator, Chain Owner. External systems: payment gateway, SMS gateway, map service.

## Changes after Assignment 1

| Change                                                                          | Reason                                                                             |
|---------------------------------------------------------------------------------|------------------------------------------------------------------------------------|
| New FR-20: administrator marks “car arrived”                                    | A job can be longer than 30 minutes. “Not completed” does not mean “did not come”. |
| FR-15: no-show = confirmed booking without “arrived” 30 minutes after start     | Follows from FR-20.                                                                |
| FR-01: customers book without an account; only the administrator logs in        | Registration makes booking slower. The schedule must stay private.                 |
| FR-16: the plate number is entered at confirmation, not before holding the time | The customer chooses a time first and gives contacts in the last step.             |
| New FR-21: administrator changes or removes a booking                           | Staff must correct mistakes and free cancelled times.                              |
| New FR-22: tire options and price are shown before booking                      | The customer wants to know the price. Similar solutions show it \[2\].             |
| New FR-23: each center has two service posts                                    | A center can serve two cars at the same time.                                      |

## Functional requirements

Priority uses MoSCoW: M = Must, S = Should. Each acceptance criterion is the pass condition of the test with the same number (FR-01 is checked by AT-01).

| ID    | Requirement: the system shall…                                                                          | P   | Acceptance criterion                                                             | Test  |
|-------|---------------------------------------------------------------------------------------------------------|-----|----------------------------------------------------------------------------------|-------|
| FR-01 | let a customer book without an account, and let only an administrator with a password open the schedule | M   | A customer books without registration. The schedule is closed without login.     | AT-01 |
| FR-02 | show active service centers with address and map pin                                                    | M   | All active centers are in the list with address and pin.                         | AT-02 |
| FR-03 | let the customer choose a service or a combined service                                                 | M   | The chosen service is saved in the booking.                                      | AT-03 |
| FR-04 | show free times based on service, car class and wheel size                                              | M   | Shown times and length match the duration table.                                 | AT-04 |
| FR-05 | create a booking for the chosen time                                                                    | M   | The booking is visible to the customer and the center.                           | AT-05 |
| FR-06 | hold the chosen time for 10 minutes during checkout                                                     | M   | A second user cannot take it. After 10 minutes without payment it is free.       | AT-06 |
| FR-07 | accept a prepayment (default 20% of price)                                                              | M   | After successful payment the status is “Confirmed”.                              | AT-07 |
| FR-08 | send an SMS confirmation                                                                                | M   | SMS with date, time and address is sent in 60 seconds.                           | AT-08 |
| FR-09 | send an SMS reminder 2 hours before the visit                                                           | S   | Sent 2 h ± 5 min before. Not sent if booked later than that.                     | AT-09 |
| FR-10 | let the customer cancel at least 2 hours before the start                                               | M   | Cancel frees the time. Later cancel is refused.                                  | AT-10 |
| FR-11 | show a technician their own schedule for a day                                                          | M   | Time, service, car class, wheel size and plate are shown. Other jobs are hidden. | AT-11 |
| FR-12 | let a technician mark a job as completed                                                                | S   | Status is “Completed” and the time is saved.                                     | AT-12 |
| FR-13 | let an administrator block time with a reason                                                           | M   | Blocked time is not free online. Blocking over bookings asks to confirm.         | AT-13 |
| FR-14 | let an administrator add a walk-in or phone booking                                                     | M   | It appears in the schedule with no overlap.                                      | AT-14 |
| FR-15 | show the owner a daily report for each center                                                           | S   | Opened, booked, cancelled, no-show, usage %. Error is 1% or less.                | AT-15 |
| FR-16 | require car class and wheel size to hold a time, and a valid plate number to confirm                    | M   | Missing car data or a wrong plate number is rejected.                            | AT-16 |
| FR-17 | refund the prepayment after a valid cancel                                                              | M   | Status is “Refunded”. Late cancel keeps the money.                               | AT-17 |
| FR-18 | let an administrator confirm “paid at center”                                                           | M   | Works when payment is off. Admin and time are logged.                            | AT-18 |
| FR-19 | let the owner add a center and services in settings                                                     | S   | New center is visible with no code change.                                       | AT-19 |
| FR-20 | let an administrator mark “car arrived”                                                                 | S   | Arrival time is saved and used in the report.                                    | AT-20 |
| FR-21 | let an administrator change the time and plate of a booking, or remove it                               | M   | The new time has no overlap. A removed booking frees the time.                   | AT-21 |
| FR-22 | show tire profile, Run Flat, number of tires and storage options, and the price                         | S   | The price changes with diameter, number of tires and storage.                    | AT-22 |
| FR-23 | offer two service posts in each center                                                                  | S   | Two bookings at one time on different posts are both accepted.                   | AT-23 |

## Non-functional requirements

| ID     | Category        | Requirement and pass condition                                                                  | P   | Test                      |
|--------|-----------------|-------------------------------------------------------------------------------------------------|-----|---------------------------|
| NFR-01 | Performance     | 95% of free-time searches take 1.5 s or less with 2,000 users online.                           | M   | NT-01 load test (k6)      |
| NFR-02 | Performance     | 300 booking requests per minute with errors 1% or less.                                         | M   | NT-02 load test (k6)      |
| NFR-03 | Availability    | Uptime 99.5% per month from 15 Oct to 15 Nov and from 1 Apr to 15 May.                          | S   | NT-03 check every minute  |
| NFR-04 | Data integrity  | 10,000 attempts to book one time create exactly 1 booking. Others get “slot taken”. No crashes. | M   | NT-04 race test           |
| NFR-05 | Security        | TLS 1.2+ in transfer and AES-256 encryption for stored phone and plate.                         | M   | NT-05 configuration check |
| NFR-06 | Usability       | 8 of 10 new users book in 90 s or less. Admin adds a walk-in in 30 s or less.                   | M   | NT-06 usability test      |
| NFR-07 | Maintainability | A new center or service is added in 1 working day with no code change.                          | S   | NT-07 staging test        |
| NFR-08 | Legal           | Databases with personal data are on servers inside Kazakhstan \[3\].                            | M   | NT-08 hosting check       |

Automated now (proof of concept): AT-01, AT-04, AT-05, AT-06, AT-10, AT-16, AT-21 and a small version of NT-04. They test the booking core and the API, not the look of the screens. SMS and payment are not implemented. All other tests are planned. NFR-05 is not met yet: name and phone are stored without encryption, so we use test data only.

## Prioritised product backlog

SP = story points. The order is the priority.

| \#  | Item                                                                  | Requirements              | SP  | Sprint | Owner   |
|-----|-----------------------------------------------------------------------|---------------------------|-----|--------|---------|
| 1   | Booking core with no double booking                                   | FR-04, 05, 06, 16; NFR-04 | 8   | S1     | Alikhan |
| 2   | Screens: center, service, car, time                                   | FR-02, 03, 04, 16         | 8   | S2     | Azamat  |
| 3   | API and database for the core scenario                                | FR-02 to 06               | 8   | S2     | Alikhan |
| 4   | Admin day schedule and walk-in                                        | FR-14                     | 5   | S3     | Azamat  |
| 5   | Admin login and SMS confirmation                                      | FR-01, 08                 | 5   | S3     | Azamat  |
| 6   | Prepayment (sandbox) and paid at center                               | FR-07, 18                 | 8   | S3     | Alikhan |
| 7   | Cancel and refund                                                     | FR-10, 17                 | 5   | S3     | Alikhan |
| 8   | Block time, arrived mark                                              | FR-13, 20                 | 5   | S4     | Azamat  |
| 9   | Technician schedule                                                   | FR-11, 12                 | 3   | S4     | Azamat  |
| 10  | Security and hosting in Kazakhstan                                    | NFR-05, 08                | 5   | S4     | Alikhan |
| 11  | Reminder, report, settings                                            | FR-09, 15, 19; NFR-07     | 8   | S4     | Both    |
| 12  | Load, usability and uptime tests                                      | NFR-01, 02, 03, 06        | 8   | S5     | Both    |
| 13  | Admin changes or removes a booking; tire options and price; two posts | FR-21, 22, 23             | –   | S1     | Alikhan |

Status on 25.12.2026. In the prototype: booking core, web screens for the four steps, map, administrator login, change and removal of bookings, plate check and price. Not done: SMS, payment and refund, time blocking, walk-in booking, customer cancel of a confirmed booking on the screen, reports and encryption. Item 13 is new scope and is not in the effort estimate.

# Standards check

We use the standards as guidance. We do not claim full conformance.

| Source                                                                       | How we apply it                                                                                                               | Where           |
|------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------|-----------------|
| ISO/IEC/IEEE 29148:2018, requirements engineering \[4\]                      | Each requirement has a unique ID, one behaviour, a priority and a way to verify it. Changes are recorded.                     | SRS             |
| ISO/IEC/IEEE 42010:2022, architecture description \[5\]                      | We name stakeholders and concerns, then show a view for them.                                                                 | Architecture    |
| Law of RK No. 94-V “On personal data and their protection”, Article 12 \[3\] | Personal data is stored inside Kazakhstan.                                                                                    | NFR-08, ADR-003 |
| ST RK 34.015-2002, technical specification for automated systems \[6\]       | Reference for the parts of a specification (purpose, requirements, acceptance). Probably not mandatory for a private product. | SRS             |

| Stakeholder concern (42010)        | View                      | Requirements            |
|------------------------------------|---------------------------|-------------------------|
| Customer: fast and correct booking | Use case, sequence, state | FR-02 to 10; NFR-01, 06 |
| Administrator: no double booking   | Sequence, ER              | FR-06, 14; NFR-04       |
| Owner: availability and growth     | Component, deployment     | FR-15, 19; NFR-03, 07   |
| Regulator: personal data           | Context, deployment       | NFR-05, 08              |

**Applicability status:** the list of national requirements is our proposal. It still needs to be confirmed with the supervisor.

# Architecture and diagrams

AutoSlot KZ is a web application with one backend (modular monolith) and one relational database. The diagrams show the target design. The proof of concept implements the booking module with SQLite, a small HTTP API, web screens and administrator login. Editable sources are in docs/diagrams.

## System context

<img src="report_files/media/image1.png" style="width:5.83333in;height:3.63513in" />

**Purpose:** show who uses the system and what it connects to. **Elements:** four user roles and three external systems. **Alternative:** a Telegram bot as the only client. We chose a web app because staff need a schedule screen. **Implementation:** each external system gets its own adapter.

## Use cases

<img src="report_files/media/image2.png" style="width:5.83333in;height:8.26643in" />

**Purpose:** show the main goals of each role. Mermaid has no use case type, so ovals are use cases. **Elements:** roles, use cases, “includes” links. **Alternative:** user stories only; they do not show all roles at once. **Implementation:** use cases match backlog items.

## Components (draft)

<img src="report_files/media/image3.png" style="width:5.83333in;height:3.13244in" />

**Purpose:** show code parts and their links. **Elements:** two screen groups, API, modules, adapters, database. **Alternative:** microservices (rejected, see ADR-001). **Implementation:** the Booking module is in autoslot/booking.py, the API in autoslot/api.py, the screens in web/index.html. Other parts are planned.

## Deployment

<img src="report_files/media/image4.png" style="width:5.83333in;height:4.22619in" />

**Purpose:** show where the system runs and where data is stored. **Elements:** browser, proxy, application, job, database, backup. **Alternative:** foreign cloud (rejected because of NFR-08). **Implementation:** planned for sprint 4.

## Sequence: booking a time

<img src="report_files/media/image5.png" style="width:5.83333in;height:3.98065in" />

**Purpose:** show the riskiest scenario, two users and one time. **Elements:** customer, API, booking module, database, payment gateway. **Alternative:** check “is it free?” and then insert (rejected, two requests can both pass the check). **Implementation:** hold() and confirm(); payment is not implemented yet.

## Data model (ER)

<img src="report_files/media/image6.png" style="width:5.83333in;height:9.10036in" />

**Purpose:** show main data. **Elements:** center, bay, customer, service, booking, time unit, payment. **Alternative:** save only start and end time and check overlap in code. We use time units with a unique key (ADR-002). **Implementation:** the proof of concept has BOOKING and SLOT_UNIT.

## Booking states

<img src="report_files/media/image7.png" style="width:5.83333in;height:5.42883in" />

**Purpose:** show the life of a booking. **Elements:** states and events. **Alternative:** separate true/false fields; they can contradict each other. **Implementation:** held, confirmed, cancelled and expired are implemented.

# Architecture decision records

## ADR-001: Modular monolith

**Status:** proposed. **Drivers:** 2 developers, small budget, NFR-03, NFR-07.

**Decision:** one backend application with separate modules.

**Alternatives:** (a) microservices: independent scaling, but more servers and network errors; (b) ready booking service (SaaS): fast start, but less control over rules and data location.

**Trade-off:** simple deployment and one database transaction. All modules are released together.

## ADR-002: Database unique key against double booking

**Status:** proposed; checked by the proof of concept. **Drivers:** FR-06, NFR-04.

**Decision:** split time into 10-minute units. The key (bay_id, unit_start) is unique. A booking inserts all its units in one transaction.

**Alternatives:** (a) check then insert in code: not safe with parallel requests; (b) lock the bay row: works in PostgreSQL, but every code path must remember the lock; (c) Redis lock: fast, but one more service and it can disagree with the database; (d) PostgreSQL exclusion constraint on time ranges: a good option, but we cannot test it with SQLite.

**Trade-off:** more rows, and times must be multiples of 10 minutes. The database itself protects the rule. The proof of concept uses SQLite, which allows one writer at a time, so we must repeat the test on PostgreSQL.

## ADR-003: Hosting in Kazakhstan

**Status:** proposed. **Drivers:** NFR-08, NFR-05.

**Decision:** application, database and backups run on a cloud provider in Kazakhstan.

**Alternatives:** (a) large foreign cloud: more services, but personal data would leave the country; (b) own server in the shop: cheap at first, but weak uptime and backup.

**Trade-off:** fewer managed services, so we do more setup ourselves.

# UX prototype

The pictures are screenshots of the working prototype with test data. The screens are in Russian. Center addresses are demo values.

<img src="report_files/media/image8.png" style="width:6in;height:3.4898in" />

Step 1: service, center and map.

<img src="report_files/media/image9.png" style="width:5in;height:3.40116in" />

Step 3: date, post and free time.

<img src="report_files/media/image10.png" style="width:6.2in;height:5.83707in" />

Steps 2, 3 and 4 on a phone screen (390 px wide).

<img src="report_files/media/image11.png" style="width:2.4in;height:4.03487in" />

Step 1 on a real iPhone (Safari), 25.12.2026. The phone was on the same local network as the laptop.

<img src="report_files/media/image12.png" style="width:4.8in;height:3.37674in" />

Administrator: day schedule with change and remove buttons.

| Screen | Scenario                                                                               | Requirements      |
|--------|----------------------------------------------------------------------------------------|-------------------|
| 1      | Customer chooses service and center on a map                                           | FR-02, 03         |
| 2      | Customer enters car data, can add tire storage, sees job time and price                | FR-03, 04, 16, 22 |
| 3      | Customer chooses date and free time                                                    | FR-04, 05, 23     |
| 4      | Time is held, customer gives contacts and sees the deposit (demo, no payment)          | FR-06, 07, 16     |
| 5      | Administrator logs in, sees the day, changes or removes a booking (walk-in is planned) | FR-01, 14, 21     |

The four booking steps follow a flow that drivers may already know from TirePro \[2\]. The design, name and colours are our own. The layout adapts to phones and laptops. We checked widths of 360, 390, 768, 1366 and 1920 px in a test browser, not on all real devices. The map uses OpenStreetMap \[9\]. Tire fitting prices are the middle of the ranges in a market table \[7\], and the storage price comes from TirePro \[8\]. Balancing and car wash prices are demo values.

## API examples (implemented in the proof of concept)

| Request                                                                                                                                               | Answer                                          |
|-------------------------------------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------|
| GET /slots?bay_id=1&date=2027-04-10&service=tire_fitting&car_class=small                                                                              | 200 {“slots”: \[“09:00”, “09:10”, …\]}          |
| POST /bookings {“bay_id”: 1, “starts_at”: “2027-04-10T10:00”, “service”: “tire_fitting”, “car_class”: “small”, “wheel_size”: 14, “plate”: “123ABC01”} | 201 {“booking_id”: “…”, “status”: “held”}       |
| The same POST again                                                                                                                                   | 409 {“error”: “Slot already taken”}             |
| POST /bookings/{id}/confirm {“plate”: “123ABC01”, “contact”: “…”}                                                                                     | 200 {“status”: “confirmed”}                     |
| POST /admin/login {“login”: “…”, “password”: “…”}                                                                                                     | 200 {“token”: “…”}; wrong password: 401         |
| POST /bookings/{id}/update {“starts_at”: “2027-04-10T11:00”, “plate”: “123ABC01”} with token                                                          | 200 {“status”: “confirmed”}                     |
| POST /bookings/{id}/remove with token                                                                                                                 | 200 {“status”: “cancelled”}; without token: 401 |

# Verification and evaluation plan

**Project aim:** a driver books a time quickly, one time is never booked twice, and the center has a clear schedule.

## Baseline

The baseline is the current manual process: phone or WhatsApp and a paper notebook. We will measure it **before** the experiments. The numbers in Assignment 1 (25% no-shows, 1-2 hour lines) come from simulated interviews. They are assumptions, not measured data.

| Metric                        | How and when we measure                                    | Baseline                                                                        | Target                                                               |
|-------------------------------|------------------------------------------------------------|---------------------------------------------------------------------------------|----------------------------------------------------------------------|
| Time to make one booking      | 10 test users, stopwatch                                   | Phone booking, same users, measured in S3                                       | 8 of 10 in 90 s or less                                              |
| Double bookings               | NT-04 race test (system)                                   | Simulation: 20 phone and message requests written in a notebook, measured in S3 | 0                                                                    |
| Time for admin to add walk-in | 3 users as admin, stopwatch                                | Writing in notebook, measured in S3                                             | 30 s or less                                                         |
| Search time (95th percentile) | k6, 2,000 virtual users, test server, 10,000 test bookings | No online search today                                                          | 1.5 s or less                                                        |
| No-show share                 | Pilot, at least 2 weeks                                    | Center records, if a center agrees                                              | 10% or less (business goal; may not be measurable during the course) |

## Test levels

| Level                        | Scope              | Tool                        | When                         |
|------------------------------|--------------------|-----------------------------|------------------------------|
| Unit and integration         | Booking rules, API | pytest                      | every change, from S1        |
| Acceptance                   | AT-01 to AT-23     | pytest and manual checklist | end of each sprint           |
| Load                         | NT-01, NT-02       | k6                          | S5                           |
| Data integrity               | NT-04              | pytest, race script         | S1 (SQLite), S2 (PostgreSQL) |
| Security, hosting, usability | NT-05, 06, 08      | TLS scan, checklist         | S4-S5                        |
| Operation                    | NT-03, NT-07       | uptime monitor, staging     | S5                           |

## Proof of concept result

The riskiest part is double booking. On 25.12.2026, 19 automated tests passed in the environment of the AI tool. There, the script scripts/race_10000.py made 10,000 attempts for one time with 100 threads: 1 booking created, 9,999 “slot taken”, 2.0 s (2 CPU cores). On a team laptop, with an earlier version of the code, the same script gave 1 booking and 9,999 “slot taken” in 14.1 s. Limits: one computer, one process, SQLite, no network. This is not yet proof for 10,000 real users.

**How to run:** pip install -r requirements.txt, then python -m pytest -q and python scripts/race_10000.py. Website: python -m autoslot.api, then open http://127.0.0.1:8000. To open it from a phone in the same Wi-Fi: python -m autoslot.api --lan (test data only, no HTTPS).

# Project plan

**Assumptions (please check):** the course has 10 weeks; we are in week 4; each student has about 18 hours per week. Effort uses three-point estimation: E = (O + 4M + P) / 6.

## Effort estimate

| Task                                     | Sprint | Owner   | O   | M   | P   | E (hours) | Depends on |
|------------------------------------------|--------|---------|-----|-----|-----|-----------|------------|
| T1 Requirements, design, plan            | S1     | Both    | 16  | 22  | 32  | 22.7      | \-         |
| T2 Booking core and tests                | S1     | Alikhan | 6   | 10  | 16  | 10.3      | T1         |
| T3 Screens for core scenario             | S2     | Azamat  | 12  | 18  | 28  | 18.7      | T1         |
| T4 API and database for core             | S2     | Alikhan | 10  | 14  | 24  | 15.0      | T2         |
| T5 Admin schedule and walk-in            | S3     | Azamat  | 8   | 12  | 18  | 12.3      | T4         |
| T6 SMS login and messages                | S3     | Azamat  | 8   | 12  | 20  | 12.7      | T4         |
| T7 Payment, cancel, refund               | S3     | Alikhan | 14  | 20  | 34  | 21.3      | T4         |
| T8 Blocks, technician, reminders, report | S4     | Both    | 14  | 20  | 30  | 20.7      | T5, T6     |
| T9 Security and deployment in KZ         | S4     | Alikhan | 8   | 12  | 22  | 13.0      | T4         |
| T10 Tests: load, usability, security     | S5     | Both    | 10  | 16  | 24  | 16.3      | T7, T8, T9 |
| T11 Final report and defence practice    | S5     | Both    | 12  | 16  | 22  | 16.3      | T10        |

Total expected effort: **179 hours**. Capacity for weeks 4-10: 2 x 18 x 7 = **252 hours**. Reserve: **73 hours (29%)**. Labour value at 3,000 KZT per hour (assumption): about 538,000 KZT.

## Schedule, sprints and milestones

| Sprint | Weeks | Sprint goal                                    | Milestone                 | E (hours) |
|--------|-------|------------------------------------------------|---------------------------|-----------|
| S1     | 4     | Specification, design, proof of concept        | M1: PA2, tag pa2          | 33        |
| S2     | 5     | One booking scenario from screen to database   | M2: midterm demo, tag mtr | 34        |
| S3     | 6-7   | Login, payment sandbox, cancel, admin schedule | M3: all main flows        | 46        |
| S4     | 8-9   | Remaining features, security, deployment       | M4: feature freeze        | 34        |
| S5     | 10    | Tests and final report                         | M5: final defence         | 33        |

**External dependencies:** payment sandbox access, SMS provider test account, map service key, cloud server in Kazakhstan, supervisor review.

**Critical chain:** T1, T2, T4, T7, T10, T11. A delay here moves the final date.

**Week load:** S2 and S5 are one-week sprints with 34 and 33 hours, close to the limit of 36 hours. S2 also has the midterm, so screen work should start in S1.

# Risk register

Probability (P) and costs are our estimates, not measured data. Impact (I): 1 = very low, 5 = very high. Score = P level x I, where P level is 1 (up to 20%), 2 (21-40%), 3 (41-60%). Cost is the estimated loss if the risk happens. EMV = P x cost.

| ID   | Risk                                                                          | P / I / score | Cost, KZT (basis)                      | EMV, KZT | Owner   | Response                                                             |
|------|-------------------------------------------------------------------------------|---------------|----------------------------------------|----------|---------|----------------------------------------------------------------------|
| R-01 | Two people book one time on the real database (PostgreSQL)                    | 20% / 5 / 5   | 60,000 (20 h rework)                   | 12,000   | Alikhan | Mitigate: unique key, race test on PostgreSQL in S2                  |
| R-02 | No access to payment sandbox in time                                          | 50% / 4 / 12  | 36,000 (12 h rework)                   | 18,000   | Alikhan | Mitigate: ask in S2; use a mock and paid-at-center (FR-18)           |
| R-03 | SMS gateway is unavailable or slow                                            | 30% / 3 / 6   | 24,000 (8 h backup provider)           | 7,200    | Azamat  | Mitigate: retry queue, admin calls the customer                      |
| R-04 | Plan is too big for two students                                              | 40% / 4 / 8   | 90,000 (30 extra hours)                | 36,000   | Azamat  | Mitigate: cut Should items (FR-09, 12, 15, 19) first                 |
| R-05 | Job time is longer than the duration table                                    | 60% / 3 / 9   | 30,000 (10 h changes)                  | 18,000   | Azamat  | Mitigate: agree table with a technician, add buffer                  |
| R-06 | Personal data leak or legal non-compliance                                    | 10% / 5 / 5   | 150,000 (50 h fix, fines not included) | 15,000   | Alikhan | Avoid: test data only; no secrets in repository                      |
| R-07 | Financial: hosting costs more than budget                                     | 25% / 2 / 4   | 45,000 (3 months x 15 000 extra)       | 11,250   | Alikhan | Mitigate: cost alert, smallest server                                |
| R-08 | Financial: SMS spam through login form raises the bill                        | 30% / 3 / 6   | 20,000 (1 000 SMS x 20)                | 6,000    | Azamat  | Mitigate: limit codes per phone and IP                               |
| R-09 | Financial: refunds and payment fees reduce shop income                        | 40% / 2 / 4   | 30,000 (example: 750 refunds x 40 fee) | 12,000   | Alikhan | Accept and monitor; confirm fees with provider                       |
| R-11 | Load targets (NFR-01, 02) come from estimates and may be wrong or not reached | 30% / 3 / 6   | 30,000 (10 h tuning)                   | 9,000    | Alikhan | Mitigate: load test at 2x expected peak; collect real booking counts |
| R-10 | Center does not give real data for the baseline                               | 50% / 3 / 9   | 18,000 (6 h own measurement)           | 9,000    | Azamat  | Mitigate: timed simulation of phone booking                          |

Total expected monetary value: **153,450 KZT** (about 51 hours). The effort reserve is 73 hours.

**Top risks:** R-02 (score 12), R-05 and R-10 (9) and R-04 (8). We check them every week.

R-11, R-03 and R-05 continue RISK-02, RISK-03 and RISK-04 of Assignment 1. The old RISK-01 (prepayment conflict) is handled by the 20% refundable deposit (FR-07, FR-17).

# Project management evidence

**Repository link:** <https://github.com/AlikhanK777/autoslot-kz>  
**Git tag:** pa2  
**Task board link:** <https://github.com/users/AlikhanK777/projects/3>

The file docs/backlog.csv contains the tasks with sprint and owner for the board. Columns of the board: Backlog, To do, In progress, Review, Done.

| Student           | Proposed tasks in S1                        | Evidence (commits, pull requests, reviews)                                                 |
|-------------------|---------------------------------------------|--------------------------------------------------------------------------------------------|
| Alikhan Kenzhebek | Booking core, tests, ADRs, effort and risks | https://github.com/AlikhanK777/autoslot-kz/commits/main                                    |
| Azamat Oralkhan   | SRS, diagrams, mockups, verification plan   | https://github.com/AlikhanK777/autoslot-kz/commit/287790b3e880034c06b658495f1157c03e7d095e |

# Supervisor feedback

| Date          | Comment | How we addressed it |
|---------------|---------|---------------------|
| We don’t have |         |                     |

# AI Use Statement

| Tool   | Purpose                                                                                     | Parts of the work                                                                                                                                                                                                                                                          |
|--------|---------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Claude | Wrote the first draft of this package from Assignment 1 and the PA2 task, in simple English | All sections, diagrams, mockups, effort and risk estimates, proof of concept code and tests; proposed changes FR-15, FR-20; website prototype (screens, admin functions, API), phone layout, proposed changes FR-01, FR-16, FR-21 to FR-23, and the update of this report. |

# References

\[1\] A. Kenzhebek and A. Kydyrkan, “AutoSlot KZ: Software requirements,” Assignment 1, APO 3215, unpublished, 2026.

\[2\] TirePro. tirepro.kz. \[Online\]. Available: https://tirepro.kz/astana/booking/

\[3\] Republic of Kazakhstan, “On personal data and their protection,” Law No. 94-V, May 21, 2013. \[Online\]. Available: https://adilet.zan.kz/rus/docs/Z1300000094

\[4\] Systems and software engineering - Life cycle processes - Requirements engineering, ISO/IEC/IEEE 29148:2018. \[Online\]. Available: https://www.iso.org/standard/72089.html

\[5\] Software, systems and enterprise - Architecture description, ISO/IEC/IEEE 42010:2022. \[Online\]. Available: https://www.iso.org/standard/74393.html

\[6\] Information technology. Technical specification for the creation of an automated system, ST RK 34.015-2002. \[Online\]. Available: https://prg.kz/Document/?doc_id=30010693

\[7\] San-Astana, “Шиномонтаж в Астане: что входит, сколько стоит,” June 2026. \[Online\]. Available: https://san-astana.kz/shinomontazh-v-astane-chto-vhodit-skolko-stoit/

\[8\] TirePro, “Сезонное хранение шин в Астане.” \[Online\]. Available: https://tirepro.kz/astana/services/sezonnoe-khranenie-shin-g-astana/

\[9\] OpenStreetMap contributors, “Copyright and License.” \[Online\]. Available: https://www.openstreetmap.org/copyright
