---
title: Issue 2740 live changes
description: Changes record for the Read saved document button fix
ms.date: 2026-12-02
---

Refs #2740. Status: implementation complete, tests passing. Tier FULL applies because src changed, but the owner brief forbids `rpi-checks.py --all`; targeted tests, mypy and ruff were run instead and the full gate is not claimed.

## Changes

* `src/api/src/zava_forward/api/web/chat.js`: `regulatorySources` renders the Read saved document button.
* `src/api/src/zava_forward/api/web/grounding-reader.js`: ordinal pattern accepts 4 or more digits.
* `src/api/src/zava_forward/api/server.py`: `/api/law/documents` no longer 403s on an allowlist; role gate, 404, 409 and 503 unchanged.
* `src/core/src/zava_forward/core/reference_grounding.py`: removed `DISPLAYABLE_SOURCES`.
* `src/api/checks/grounding_reader_browser_check.py`: no longer imports the removed constant.
* `src/api/tests/test_lawstore.py`, `src/api/tests/test_grounding_reader.py`: regression tests.
* `docs/reference/research/2026-12-02-issue-2740-read-button-evidence.md`, `docs/reference/README.md`, `docs/reference/log.md`: evidence note and index.

## Validation

* API tests (lawstore, grounding_reader, content_standard, accessibility_baseline, list_export_inventory): 116 OK, 14 skipped.
* Core `test_reference_grounding`: 26 OK.
* API mypy clean; ruff check clean; ruff format clean on changed Python files (`test_lawstore.py` was unformatted at HEAD).
* Scenario manifest recipe hash: the changed browser check is not manifest-tracked, so no update.
* Not run: hosted CI, full gate, live redeploy.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| C1 cause | Proven | Evidence note, Cause section |
| C2 every grounded regulatory reference with a saved document openable | Proven locally, unproven live | Seeded-store test; demo not redeployed |
| C3 telemetry works | Proven by scope | No telemetry code changed |
| C4 regression tests | Proven | Tests listed above |
| C5 targeted tests and ruff | Proven | Validation |
| C6 local commit | Proven | Commit on `test/read-button-live-20261202T223558Z`, not pushed |
| Owner "sources 3,4" transcript matched | Unproven | Transcript unavailable |
| Lookup panel button live | Unproven | Panel not drivable headless; pre-fix image |

## Residual risk

Removing the allowlist widens #2693 decision U3 (display rights); recorded in the evidence note.
