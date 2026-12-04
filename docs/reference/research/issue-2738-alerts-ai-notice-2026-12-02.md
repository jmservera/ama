---
title: Regulatory alerts panel, plain-language checkbox removed, issue 2738
description: Alerts panel always shows its explanation, no mode checkbox or role notes, with a short AI-generated notice; live baseline and local proof
ms.date: 2026-12-02
---

Synthetic demo, desktop only. Nothing was deployed or pushed.

## Changes

* The Regulatory alerts panel (`regulatoryAlertsPanel` in `chat.js`) no longer has the "Plain-language explanations" checkbox, its state text or its help text, and no longer shows the role, data-handling and Legal, Compliance and DPO notes block.
* Explanations are always shown. The "In plain words:" prefix is gone from the four coverage explanations and from the no-source line in the alerts panel.
* One short notice follows the explanation: "This explanation is AI generated."
* The cited regulatory lookup panel is unchanged: it keeps its own toggle, notes block and prefixed copy. The two shared helpers stay, and `regulatorySources` takes a flag to drop the prefix for the alerts panel.
* No `src/core` file changed. The telemetry code (`chat_panel.py`, `assistants.py`, `telemetry.py`) holds no alerts copy, so `invoke_agent` spans, model and token capture are untouched.

## Evidence

| Check | Result |
| --- | --- |
| Live baseline, `ca-cutover-test-demo-api` revision 0000312 (Playwright staff sign-in) | 1 checkbox, toggle text, notes block with DPO text, 1 "In plain words:" line, no AI notice: [live-before.json](./issue-2738-alerts-ai-notice-2026-12-02/evidence/live-before.json), [screenshot](./issue-2738-alerts-ai-notice-2026-12-02/evidence/live-before-alerts-panel.png) |
| Local after-state (Playwright, real server, synthetic alert) | 0 checkboxes, no toggle text, 0 "In plain words:", 0 notes blocks, no DPO text, 1 visible AI notice, explanations visible in the alert and empty states: [local-after.json](./issue-2738-alerts-ai-notice-2026-12-02/evidence/local-after.json), [alert](./issue-2738-alerts-ai-notice-2026-12-02/evidence/local-after-alerts-panel.png), [empty](./issue-2738-alerts-ai-notice-2026-12-02/evidence/local-after-alerts-empty.png) |
| `src/api` tests that read `chat.js` or `style.css` (55 modules, includes `test_accessibility_baseline`, `test_content_standard`) | 767 tests pass, 1 skipped |
| `checks/regulatory_ux_check.py` (Playwright, 21 browser states, keyboard, reflow, roles) | pass; axe not run (script not available locally) |
| `src/core` `test_telemetry*` | 26 pass, 2 errors (`opentelemetry.exporter` not installed); the same 2 errors occur without this change |
| ruff check and format, mypy in `src/api` | clean |

Scripts: [probe_alerts.py](./issue-2738-alerts-ai-notice-2026-12-02/probe_alerts.py), [local_proof.py](./issue-2738-alerts-ai-notice-2026-12-02/local_proof.py).

## Limits

* The live after-state is unproven: showing it needs a new image and revision, an Azure change this goal does not authorise.
* Live telemetry was not re-queried because no telemetry code changed; the guarantee rests on the unchanged `src/core` files and the passing `test_chat_panel`.
* The alert card still says "No AI model is used for any role" about the checks while the new notice says the explanation is AI generated. The owner instruction was followed; the owner should decide whether that line needs rewording.
* No person-run assistive-technology test, DPO or Legal review (not needed for the demo).
