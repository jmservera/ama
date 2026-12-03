---
applyTo: '.copilot-tracking/changes/2026-12-03-issue-2736-live-verify2-changes.md'
title: Issue 2736 live verify2 plan
ms.date: 2026-12-03
---

## Plan

* [ ] Phase 1: rules fallback for `reference-contract` and `isolation-withheld` on case chats (`chat_panel.py`), with tests.
* [ ] Phase 2: partial-reference "complete <document noun>" limitation exemption in `unsupported_claims`, with tests.
* [ ] Phase 3: research note under `docs/reference/research/`, index and log entries, per-criterion table.
* [ ] Phase 4: targeted tests, ruff, mypy; one review; local commit.

Tier FULL (src code changes); the coordinator runs the gate. No `rpi-checks.py --all` here.
