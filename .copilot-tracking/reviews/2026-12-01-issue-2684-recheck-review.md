# Issue 2684 recheck review (2026-12-01)

Execution: one review, after implementation. Outcome: conformant for the change; later work routed.

* The change is one regex plus tests. The guard is untouched, so unsupported figures and statuses are still withheld; case isolation stays with `ChatIsolation`.
* Tests fail without the fix and pass with it; chat modules pass; ruff passes; mypy shows the same pre-existing errors.
* Routed later work, in rank order: (1) build, deploy and re-probe the funding question live; (2) fix the stray-container deploy pattern (revisions 0000289 and 0000291, image updates without `--container-name`); (3) add a panel-level test with a multi-segment case id; (4) compare the full core failures against a clean baseline.
* Criteria 2 and 3 are partly proven only; see the changes record table.
