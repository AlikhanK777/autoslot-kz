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
