---
title: Details, issue 2771 live verification
ms.date: 2026-12-03
---

* Step 1: `live_verify.py` signs in, opens the Resident tab, presses Draft with AI, edits, presses Send Email, records the `window.open` arguments and post-click requests.
* Step 2: `sg_capture.py` asks six staff-grounding questions through `/api/chat`; App Insights is read through `az monitor log-analytics query`.
* Step 3: `run_staff_grounding.py` prepare, register, run (6 items, `gpt-6.2-sol`), results; evaluator version deleted through the SDK.
* Step 4: evidence under `docs/reference/research/2026-12-03-issue-2771-live-verification/`, note `issue-2771-live-verify-2026-12-03.md`, index and log entries.
