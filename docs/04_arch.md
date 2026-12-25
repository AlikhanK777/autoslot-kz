# Architecture and diagrams

AutoSlot KZ is a web application with one backend (modular monolith) and one relational database. The diagrams show the target design. The proof of concept implements only the booking module with SQLite and a small HTTP API. Editable sources are in docs/diagrams.

## System context

![](diagrams/1_context.png)

**Purpose:** show who uses the system and what it connects to. **Elements:** four user roles and three external systems. **Alternative:** a Telegram bot as the only client. We chose a web app because staff need a schedule screen. **Implementation:** each external system gets its own adapter.

## Use cases

![](diagrams/2_usecase.png)

**Purpose:** show the main goals of each role. Mermaid has no use case type, so ovals are use cases. **Elements:** roles, use cases, "includes" links. **Alternative:** user stories only; they do not show all roles at once. **Implementation:** use cases match backlog items.

## Components (draft)

![](diagrams/3_component.png)

**Purpose:** show code parts and their links. **Elements:** two screen groups, API, modules, adapters, database. **Alternative:** microservices (rejected, see ADR-001). **Implementation:** the Booking module is in autoslot/booking.py, the API in autoslot/api.py. Other parts are planned.

## Deployment

![](diagrams/4_deployment.png)

**Purpose:** show where the system runs and where data is stored. **Elements:** browser, proxy, application, job, database, backup. **Alternative:** foreign cloud (rejected because of NFR-08). **Implementation:** planned for sprint 4.

## Sequence: booking a time

![](diagrams/5_sequence.png)

**Purpose:** show the riskiest scenario, two users and one time. **Elements:** customer, API, booking module, database, payment gateway. **Alternative:** check "is it free?" and then insert (rejected, two requests can both pass the check). **Implementation:** hold() and confirm(); payment is not implemented yet.

## Data model (ER)

![](diagrams/6_er.png)

**Purpose:** show main data. **Elements:** center, bay, customer, service, booking, time unit, payment. **Alternative:** save only start and end time and check overlap in code. We use time units with a unique key (ADR-002). **Implementation:** the proof of concept has BOOKING and SLOT_UNIT.

## Booking states

![](diagrams/7_state.png)

**Purpose:** show the life of a booking. **Elements:** states and events. **Alternative:** separate true/false fields; they can contradict each other. **Implementation:** held, confirmed, cancelled and expired are implemented.
