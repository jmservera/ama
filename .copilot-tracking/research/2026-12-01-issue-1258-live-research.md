# Research: issue 1258 live (2026-12-01)

Refs #1258. Synthetic demo, desktop only. Base 90f0783cd1.

* Research disposition: executed (issue body, last worker note r10, source and tests read).
* Planning Readiness: Ready.
* Findings: criteria 1 to 4 are ticked and covered by 147 core tests (r10). Criterion 5 needs a pushed head, FULL receipt and hosted CI, which this brief forbids.
* Gap found: the ancestor sync failure is tested at the HTTP route only for the immediate parent of the archive (`test_parent_folder_sync_failure_is_audited_as_unconfirmed_and_retry_is_sound`). Failure of a higher ancestor (grandparent) is covered only at core and runner level, not through `/api/ranking/publish` (audited 409 `committed_unconfirmed`, path-free, retry sound).
* Smallest change: one API regression test faulting the grandparent directory sync. No src change, so focused tier.
