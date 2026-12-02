---
title: Issue 2738 details
ms.date: 2026-12-02
---

# Phase details

* P1: `chat.js` alerts panel only; lines for `regulatoryPlainMode(root, "alerts-plain-mode")` and `regulatoryGuidance(me.user.role)` removed from the alerts `root.append`; four `explanation.textContent` strings lose the prefix and are re-capitalised; `regulatorySources(alert.citations, "")`.
* P2: `style.css` add `.regulatory-ai-notice{color:var(--muted);margin:.25rem 0}`.
* P3: tests listed in the plan; browser harness lines about `#alerts-plain-mode` replaced by absence assertions and a visible-explanation assertion.
* P4: commands: `python3 -m unittest` for the touched tests from `src/api` with the documented PYTHONPATH; `src/core` tests `test_telemetry*`; `ruff check`, `ruff format --check` on touched Python; `python3 -m mypy` in src/api.
