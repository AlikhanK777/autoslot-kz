## ADR-001: Modular monolith

**Status:** proposed. **Drivers:** 2 developers, small budget, NFR-03, NFR-07.

**Decision:** one backend application with separate modules.

**Alternatives:** (a) microservices: independent scaling, but more servers and network errors; (b) ready booking service (SaaS): fast start, but less control over rules and data location.

**Trade-off:** simple deployment and one database transaction. All modules are released together.
