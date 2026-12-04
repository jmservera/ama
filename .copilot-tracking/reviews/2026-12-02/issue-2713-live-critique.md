---
title: Issue 2713 live critique
ms.date: 2026-12-02
---

Executed once on the final candidate plan. Verdict: proceed with amendments, all applied directly.

* Risk: edits to `telemetry.py` collide with #2708. Applied: new keys go after `db_error_message`, the new method is a separate hunk, tests live in a new file.
* Risk: spans in tight loops. `ReferenceGrounding` calls `provision` up to 30 times per chat turn. Applied: one span per public `LawStore` call is cheap; the grounding bundle adds one summary span, not one per source.
* Risk: id leakage. Applied: source id must pass the existing id pattern; anything else is dropped, not truncated.
* Risk: telemetry breaking a read. Applied: the helper only sets attributes through `annotate`, which validates and never raises.
* Claim limit: live proof needs a deploy, which is not permitted. Criteria stay "fixed in code and tests, not proven live".
