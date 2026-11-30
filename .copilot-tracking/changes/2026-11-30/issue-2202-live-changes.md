# Changes: issue 2202 live proof (2026-11-30)

Tier: focused. Basis: edits are to `tools/` and documentation only; no `src/`, workflow, dependency, Dockerfile, infrastructure or security-control change. Hosted CI for the exact head is not observed (local commit, no push); full gate not run by instruction.

## Files

* tools/demo_preflight.py: `check_deployment` accepts an immutable 7 to 40 hex commit tag as well as `@sha256:`; `:latest` and unpinned images still fail.
* tools/test_demo_preflight.py: commit-tag pass case and a short non-commit tag fail case.
* docs/reference/research/issue-2202-live-2026-11-30.md and issue-2202-live-20261130T113110Z/: note, raw output, probes, screenshots.
* docs/reference/README.md, docs/reference/log.md: index paragraph and log entry.

## Validation

* `python3 -m unittest tools.test_demo_preflight`: 12 tests OK. `ruff check` and `ruff format --isolated --line-length 100 --check`: pass.
* Live preflight after the fix: 16 pass, 0 fail, 3 unavailable. Probes: sensor loop 30 of 30 200; chat routing all POSTs 200; resident consent toggles; coverage exit 0.
* Azure: read-only, no resource created, none to delete. Witness note: tools edits were made before the plan-done boundary; the witness may qualify `implement-start`.

## Per-criterion table (issue 2202, unticked criteria)

| Criterion | Status | Basis |
| --- | --- | --- |
| Revisions Running and Healthy | Proven | preflight.txt, az-revisions.txt |
| ZF_CONTAINER_HARDENING enforced | Proven | `enforced` on 3 apps and 5 jobs |
| Rollback noted | Noted, not exercised | Single revision mode; redeploy prior tag/digest; drills not authorised |
| Agents app difference explained | Proven | No ingress, no hosted probe (queue worker); same hardening |
| Sensor charts | Proven | chart probe, 30 of 30 GETs 200 |
| Map gauges | Proven | card probe, meter elements |
| Consent checkbox | Proven | resident probe unchecked then checked |
| Chat routing | Proven | six questions, all POSTs 200; one transient 90 s stall in the first run (SQL write-lock) |
| Half of homes with readings | Proven (58.9% stored readings; 0 fresh now) | coverage tool exit 0 |

Unproven: rollback drill, job image digest to commit provenance (registry firewall), SQL cohort and consent counts (SQL unreachable), generative answer quality (not a criterion).
