---
title: Issue 2708 live critique
ms.date: 2026-12-02
---

Single final-candidate critique. Verdict: Proceed with changes. All findings dispositioned directly; none conflicts with a confirmed decision.

| # | Finding | Disposition |
| --- | --- | --- |
| 1 | Root-cause producer of the leftover result set is not identified live | Accepted. The fix is producer-independent (drain, close, retry) and the research note states medium confidence. |
| 2 | Retrying inside a transaction could replay a write | Rejected as a risk: the busy error is raised before the statement starts, so nothing ran; retry is limited to that message and once. |
| 3 | Draining with `nextset()` can surface a late THROW | Accepted: only drain after a successful execute; a drain error is logged by type and not raised away from a statement that succeeded. |
| 4 | New logs must not leak case text | Accepted: only hash, counts, closed codes and identifier names; test pushes a question containing an e-mail and name through the redactor and asserts absence. |
| 5 | Spend hold on background proposals is a separate fault | Accepted as out of scope: a spend authority control; routed as follow-up. |
| 6 | Live proof of the fix needs a deploy | Accepted: the brief forbids push and production change; recorded as unproven for C1 live. |
