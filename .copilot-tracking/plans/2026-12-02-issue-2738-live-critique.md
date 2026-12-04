---
title: Issue 2738 critique
ms.date: 2026-12-02
---

# Critique (executed once, independent self-review of the final candidate)

Verdict: Proceed with changes.

* C1 The new notice must not use class `notice`: the existing browser harness asserts a single `.notice` in the panel. Applied (class `regulatory-ai-notice`).
* C2 `regulatorySources` is shared with the lookup panel; removing the prefix globally would silently change the lookup panel. Applied (prefix parameter).
* C3 Removing `regulatoryGuidance` from the lookup panel is out of scope and would break role-help tests. Rejected as scope creep; kept.
* C4 Static templates are labelled AI generated while the panel says no model is used for checks. Real wording conflict; owner instruction is authoritative. Recorded as a follow-up, not changed.
* C5 Add a regression test that the lookup panel still has its own toggle. Applied.
