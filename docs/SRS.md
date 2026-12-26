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
