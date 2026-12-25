# Standards check

We use the standards as guidance. We do not claim full conformance.

| Source | How we apply it | Where |
|---|---|---|
| ISO/IEC/IEEE 29148:2018, requirements engineering [4] | Each requirement has a unique ID, one behaviour, a priority and a way to verify it. Changes are recorded. | SRS |
| ISO/IEC/IEEE 42010:2022, architecture description [5] | We name stakeholders and concerns, then show a view for them. | Architecture |
| Law of RK No. 94-V "On personal data and their protection", Article 12 [3] | Personal data is stored inside Kazakhstan. | NFR-08, ADR-003 |
| ST RK 34.015-2002, technical specification for automated systems [6] | Reference for the parts of a specification (purpose, requirements, acceptance). Probably not mandatory for a private product. | SRS |

| Stakeholder concern (42010) | View | Requirements |
|---|---|---|
| Customer: fast and correct booking | Use case, sequence, state | FR-02 to 10; NFR-01, 06 |
| Administrator: no double booking | Sequence, ER | FR-06, 14; NFR-04 |
| Owner: availability and growth | Component, deployment | FR-15, 19; NFR-03, 07 |
| Regulator: personal data | Context, deployment | NFR-05, 08 |

**Applicability status:** the list of national requirements is our proposal. It still needs to be confirmed with the supervisor.
