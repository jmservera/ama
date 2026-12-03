---
title: Issue 2736 verify4 research
ms.date: 2026-12-03
---

Research disposition: executed. Planning Readiness: Ready.

* Revision `ca-cutover-test-demo-api--0000316` (image `a5925af46`) is healthy at 100% traffic.
* The safety question "What is blocking this case?" (general skill) is withheld on ZF-2025-0122 and ZF-2025-0148 with `isolation-withheld`.
* The container log line is `chat-withheld skill=general reason=isolation-withheld gate=<withheld>`. The log redaction filter (`diagnostic_logging._safe_arg`) keeps only token-like string arguments, so the shipped diagnostic string (`reply other-case match_len=N`, with spaces) is replaced whole. Cause of the missing diagnostic: proven. Scope, length and route are not readable live.
* The colliding field is therefore not proven live. A scan of 50 cases visible to the test role found common short whole-field values on high-sensitivity paths (for example `officer`, `invoice`, `received`, `digital`, `exit`), but the reply text is not retained, so none can be tied to the withhold. An answered Funding evidence reply on the same case contained none of them.
* Staff grounding with case context on ZF-2025-0122, six items, judge gpt-6.2-sol: 0 of 6 (baseline 2 of 6), same as revision 0000315. The judge cites missing citation metadata and added claims.
* Evidence: `docs/reference/research/issue-2736-live-verify4-2026-12-03.md`.
