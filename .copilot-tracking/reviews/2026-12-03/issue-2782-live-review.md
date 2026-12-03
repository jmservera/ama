---
title: Issue 2782 live review
ms.date: 2026-12-03
---

Single post-implementation review, executed once. Boundary: this branch diff against its base plus the live apply evidence. Outcome: conformant with routed follow-ups; no open material finding.

## Findings

| ID | Severity | Finding | Routing |
| --- | --- | --- | --- |
| R1 | Medium | `assistant_events` prune is impossible (append-only ledger table). The `--prune-retry-events` flag remains a no-op. | Owner decision on an alternative (filter in readers), later Research |
| R2 | Low | Consent expiry is verified only by a SQL job; no API exposes it, so the check row stays BLOCKED. | Later Plan: add a read-only expiry route |
| R3 | Low | Homes with no prior control (0031, 0054, 0101, 0119, 0141, 0151) got controls without a consent audit row. | Documented; no action |
| R4 | Low | `job-live-simulator` digest FAIL and the receiver failure are outside this issue. | Separate item |
| R5 | Low | `ZF-2025-0030` freshness depends on the ingest slot and may flap. | Re-run the check before the demo |

## Checks

* Scope: only allowlisted ids changed; 274 non-cohort controls kept (inspect shows 274).
* Secrets: none in artifacts or evidence.
* Tests: targeted tests, ruff and mypy as recorded in the changes record. Hosted CI is the gate and was not observed.
