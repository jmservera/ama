---
title: Issue 2739 review
ms.date: 2026-12-03
---

# Review (executed once)

Boundary: working-tree diff against `af41b219de` plus the evidence note.

Outcome: conformant locally; live proof of C5 outstanding.

| Check | Result |
| --- | --- |
| Critique findings 1, 2, 4 applied; finding 3 recorded as follow-up | Pass |
| Non-429 failures, timeouts and settlements at or after 40 seconds stay held | Pass (tests) |
| Zero settlement still consumes call budget and shows in `failures`; `unknown_liabilities` unchanged | Pass (tests) |
| `REJECTED_USAGE` is shared but never mutated; event payload is serialised | Pass (read) |
| Per-criterion table does not claim C5, C6 or C7 as proven | Pass |
| Secrets in artifacts | None; probe asserts credentials absent from output |

Open items routed to later work: redeploy and live repeat for C5; trusted 429 signal on the worker-permit path; Foundry portal rendering (C6) and old error root causes (C7) cannot be proven for the demo. Human review and hosted CI remain required and unchecked.
