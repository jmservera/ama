# Research 2026-12-04: issue 2737 live loop (task issue-2737-live)

Disposition: executed (reuse of prior notes r324, latency, r345 for baseline; fresh live probe on the current revision).

* Issue body has no tick boxes; criteria C1 to C7 come from docs/reference/research/issue-2737-chat-limits-2026-12-02.md.
* Prior sibling commit b67d2349bc (r345) left unproven: model-backed multi-turn thread, per-question call limit live, 429 behaviour, empty-reply cause on 0122, counter running ahead from question 92.
* Live revision at open: ca-cutover-test-demo-api--0000346 (image r6-a4b3d4c02, created 22:24:57Z).
* Plan: compare deployed source to HEAD, run a fresh multi-agent and a model-backed multi-turn probe, read App Insights, test local chat_panel, probe 429 handling in code for a real defect.

Planning Readiness: Ready

## Findings (live, revision 0000346, 22:57Z)

* Multi-agent question, 4 fresh threads each: ZF-2025-0148 4 of 4 merged answers (12.6 to 20.7 s). ZF-2025-0122: 2 of 4 withheld with reference-contract after 2 model calls (16.4 s, 15.8 s), 1 workflow-only fallback after one call, 1 answer (35.9 s). This reproduces the r324 empty-reply withhold and refutes the r345 "not reproduced" reading as a stable result.
* Code path: chat_panel.py consulted agents; an empty `answer` parses to None (not failed), an invalid reply is failed; when no section remains the turn is withheld with the evidence-fields text although the deterministic case rules could answer.
* Fix candidate: treat "no consulted agent gave a usable answer" like other ungrounded outcomes so the recorded case rules answer with the fallback note; keep all gates for usable answers.
* Model-backed thread: 20 question mixed thread planned.
