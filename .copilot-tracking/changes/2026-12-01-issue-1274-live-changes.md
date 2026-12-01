---
title: Issue 1274 live changes (2026-12-01)
---

## Planned changes

* tools/install-actionlint.py: cap the decompressed member read at `MAX_BYTES`.
* tools/test_install_actionlint.py: oversize-member regression.

Tier: focused (no src, no workflow change).

## Implemented

* `extract()` reads the member with `source.read(MAX_BYTES + 1)` and raises InstallError over the limit before creating the destination.
* New test `test_oversize_member_is_rejected_and_installs_nothing`.

## Proof

* With the installer change stashed the new test FAILS; with it, `tools.test_install_actionlint` plus `tools.test_rpi_checks` run 161 tests OK (2 skipped). `mypy --strict` clean; ruff format clean; ruff E/F/I/B/UP shows only the 24 pre-existing E501 at width 88 (same count on the base).
* No workflow changed (WORKFLOW_HASHES unchanged), no Azure, no credentials, no push. Tier: focused.
* Live (2026-12-01): real official browser and API sources both returned the archive matching pinned size 2080472 and SHA-256; nothing executed.

## Per-criterion table

| Criterion | Verdict |
| --- | --- |
| 1 exact failing endpoints for #1243/#1271/#1273 | Unproven: actionlint endpoint proven earlier; AWF 0.28.23 and #1273 logs not retained, AWF bootstrap is upstream-owned |
| 2 bounded fail-closed retrieval | Proven; extraction now bounded too |
| 3 focused regressions | Proven (new oversize-member case) |
| 4 real checksum verification, hosted CI on reviewed exact head | Partly proven: real digest verification on both official sources today; hosted CI needs a push, forbidden here |
| 5 resume route | Proven (merged #1275) |
