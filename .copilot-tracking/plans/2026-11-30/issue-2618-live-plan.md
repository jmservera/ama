---
title: Issue 2618 plan, gap_check task
ms.date: 2026-11-30
---

## Goal

Add a read-only `gap_check` AI task backed by Microsoft-Decision-1.1, registered with a bounded
constructed-fixture release record, wired into the document panel and chat, with a manual fallback.
Tier: FULL (src change), but `rpi-checks.py --all` is not run; targeted tests, mypy and ruff run.

## Phases

* [x] Phase 0: Bicep deployment and live deploy (done in research; evidence in the evidence dir)
* [x] Phase 1: core `gap_check.py`, `Ai.decision()`, registry, contract and monitoring entries
* [x] Phase 2: `Store.gap_check`, API action `gap-check`, chat intent and source label
* [x] Phase 3: web panel button and result list, chat label
* [x] Phase 4: focused tests, mypy, ruff, accessibility and content-standard tests
* [x] Phase 5: live Decision call from the Python client, research note in docs/reference, cleanup

Details: [issue-2618-live-details.md](../../details/2026-11-30/issue-2618-live-details.md)
