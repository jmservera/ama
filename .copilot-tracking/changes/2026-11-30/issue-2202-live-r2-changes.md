# Changes: issue 2202 second live proof (2026-11-30 evening)

Tier: focused. Basis: documentation and evidence files only; no `src/`, `tools/`, workflow, dependency, Dockerfile, infrastructure or security-control change. Hosted CI for the exact head is not observed (local commit, no push); `rpi-checks.py --all` was not run, by instruction. Witness note: the note, index and log edits were made before the `implement-start` boundary, so the witness may qualify it.

## Files

* docs/reference/research/issue-2202-live-2026-11-30-r2.md: evening note with evidence, observations, per-criterion table.
* docs/reference/research/issue-2202-live-20261130T224000Z/: preflight, az output, probe scripts (load wait replaces networkidle), probe JSON, screenshots, simulator job log extracts.
* docs/reference/README.md, docs/reference/log.md: index paragraph and log entry.

## Validation

* Live read-only: `demo_preflight.py --expect-commit` 14 pass, 3 fail, 2 unavailable. Probes: sensor loop 30 of 30 200; map card meters; resident consent unchecked then checked; chat routing seven POSTs all 200.
* Azure: read-only, no resource created, none to delete. Secret scan of the evidence directory for sign-in values and token patterns: clean.

## Per-criterion table (issue 2202, unticked criteria)

| Criterion | Status | Basis |
| --- | --- | --- |
| Revisions Running and Healthy | Proven | preflight.txt, az-apps.txt |
| ZF_CONTAINER_HARDENING enforced | Proven | `enforced` on 3 apps and 5 jobs |
| Rollback noted | Noted, not exercised | Single revision mode; redeploy prior tag or digest; drills not authorised |
| Agents app difference explained | Proven | No ingress, no hosted probe (queue worker); same hardening |
| Sensor charts | Proven | 30 of 30 GETs 200 |
| Map gauges | Proven | meter elements with text, no animations |
| Consent checkbox | Proven | resident probe |
| Chat routing | Proven | six questions routed or refused, all POSTs 200; slow under write-lock contention |
| Half of homes with readings | Proven earlier, not re-run | 58.9% on the morning pass; readings now stale |

Unproven: fresh readings (simulator job failing since 21:52 UTC, tag demo-0e6bd31bdaf4, #2636 not deployed), rollback drill, job image digest to commit provenance (registry firewall), SQL cohort and consent counts (SQL unreachable), build commit report (image built without ZF_BUILD_COMMIT).
