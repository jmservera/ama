---
title: Issue 2708 GenAI telemetry critique
ms.date: 2026-12-02
---

Critique executed once on the final candidate plan. Verdict: Proceed with changes. All findings dispositioned directly.

| ID | Finding | Disposition |
| --- | --- | --- |
| K1 | Recording briefing prompt and response would send resident names to App Insights; `redact` does not mask names | Applied: no text content for `Ai.run` tasks; hash, length and counts only; reason documented |
| K2 | Propagating tokens upward must not double count the metric counter | Applied: the counter stays on the `chat` span; ancestors only get span attributes |
| K3 | Chat already sets receipt tokens on spans through `annotate`; summed usage must agree | Applied: both write the same value for one call; a test pins the chat turn |
| K4 | Adding `general` to CAPABILITIES may break closed-vocabulary tests | Applied: run `test_telemetry` and `test_chat_panel`; update the closed set deliberately |
| K5 | Gap-check content could carry document text | Applied: only fixed item questions and per-item status are passed to `exchange` |
| K6 | `zf.model.kind=none` must not overwrite a real kind | Applied: only set when no model call was recorded on that span |
