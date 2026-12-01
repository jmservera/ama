---
title: Unlistable archive directory regression for ranking publication (#1259), run 12
description: Adds a real mode-0 archive directory scenario to the runner tests with mutation red-before and per-criterion status
ms.date: 2026-12-01
---

Scope: synthetic demo, desktop only. Local filesystem test; no Azure resource was created or changed and no credential was used. `src/` is unchanged (test-only), so the FOCUSED tier applies and `rpi-checks.py --all` was not run.

## New angle

Earlier runs covered a locked parent, an ancestor file, loops, links and a mocked stat failure. An existing archive directory that cannot be listed (real EACCES at the listing step, after a successful stat) was not covered.

## Evidence

* Probe through `runner.run` on a synthetic signed registry: mode 0 gives verify and schedule `problem` with due null, and publish `refused archive_unreadable`; no path in the output.
* New scenario `unlistable_directory` joins `test_unusable_archive_is_unknown_for_every_operation_and_writes_nothing`. From `src/core`: `PYTHONPATH=src:tests python3 -m unittest test_ranking_publication_runner test_ranking_publication -q`: 117 tests, OK.
* Red-before by mutation: `_names` swallows an `OSError` from `os.listdir` and returns `[]`. The new subtest fails, as do two existing unreadable-archive tests. Source restored; the diff shows tests only.
* ruff check and format pass on the test file.

## Criteria

| Criterion | Status |
| --- | --- |
| 1 to 3 (ticked) | Proven; listing-step EACCES now also covered on a real filesystem |
| 4 Regressions for schedule, verify, publish plus absent coverage; failing before fix | Proven (117 tests; mutation red; pre-fix red in the 2026-11-18 failing-first note). Ticking stays with the owner |
| 5 RPI, FULL receipt, independent exact-head assessment, hosted checks | Unproven and process-gated: nothing pushed; no src change so no FULL receipt applies |

Live applicability: the apps are image-based and no ranking publication job exists, so Azure cannot prove or disprove this.
