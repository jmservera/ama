---
title: Issue 2708 live review
ms.date: 2026-12-02
---

Refs #2708. Review executed once, after implementation. Outcome: conformant for the local scope, with open work routed to follow-ups.

## Assessed boundary

Uncommitted diff on `test/assessment-telemetry-live-20261202T141114Z` against the base, the two new test files and the research note.

## Findings

| ID | Severity | Finding | Routing |
| --- | --- | --- | --- |
| R1 | Medium | The fix and the new diagnostics are not proven on the live app; no deploy is permitted | Follow-up 1 |
| R2 | Medium | Background proposals end `ProposalFailed:financial-held` and `AI_LIMIT_BREACH authority-unknown` floods the console; the new `agent-call` line now makes each visible | Follow-up 2 |
| R3 | Low | The statement that leaves results unread is not identified (exec returned 404); the fix does not depend on it | Follow-up 3 |
| R4 | Low | No test asserts the new `sqlstate=` field of the 500 log line | Follow-up 3 |
| R5 | Info | Existing fake drivers lack `nextset` and `close`, so a warning is logged in those tests; behaviour is unchanged | None |

## Checks

* Retry safety: the busy refusal happens before the statement starts, so one repeat is safe, including inside a transaction. A second refusal is raised.
* Disclosure: the record holds a hash, counts, closed codes and names only; a test passes an e-mail and a name through the redactor.
* No web UI file changed.
