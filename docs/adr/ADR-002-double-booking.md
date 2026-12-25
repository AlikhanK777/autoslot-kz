## ADR-002: Database unique key against double booking

**Status:** proposed; checked by the proof of concept. **Drivers:** FR-06, NFR-04.

**Decision:** split time into 10-minute units. The key (bay_id, unit_start) is unique. A booking inserts all its units in one transaction.

**Alternatives:** (a) check then insert in code: not safe with parallel requests; (b) lock the bay row: works in PostgreSQL, but every code path must remember the lock; (c) Redis lock: fast, but one more service and it can disagree with the database; (d) PostgreSQL exclusion constraint on time ranges: a good option, but we cannot test it with SQLite.

**Trade-off:** more rows, and times must be multiples of 10 minutes. The database itself protects the rule. The proof of concept uses SQLite, which allows one writer at a time, so we must repeat the test on PostgreSQL.
