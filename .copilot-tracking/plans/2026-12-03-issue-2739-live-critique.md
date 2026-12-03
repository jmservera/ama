---
title: Issue 2739 critique
ms.date: 2026-12-03
---

# Critique (executed once, rubber-duck agent)

Verdict: proceed with changes. All four findings are compatible with confirmed decisions and applied directly.

| # | Finding | Disposition |
| --- | --- | --- |
| 1 | The 429 handler also covers credential acquisition and configurable endpoints; zero settlement must be limited to a response from the model request | Applied: settle as `rate-limited` only when the HTTPError carries code 429, was raised after dispatch to the configured endpoint (URL starts with `self.endpoint`); everything else stays held |
| 2 | Keep the 40 second age guard | Applied: the existing age check stays for the new outcome; boundary tests added |
| 3 | Worker-permit path (`assistants.py` 3697-3716, `ai.py` envelope) still maps to `provider-unavailable` | Recorded as follow-up; no trusted 429 signal exists on that path, and an arbitrary worker outcome must not count as financial proof |
| 4 | Include reasoning tokens zero | Applied: zero usage carries `cached_tokens=0` and `reasoning_tokens=0`; tests check failures, call budget and `window_use` |
