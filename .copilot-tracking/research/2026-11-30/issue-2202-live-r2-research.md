# Research: issue 2202 second live pass (2026-11-30 evening)

Status: complete. Disposition: executed (read-only live re-read; morning note reused as baseline). Planning Readiness: Ready.
Unticked criteria: revisions Running and Healthy, hardening enforced with rollback noted, agents-app difference, owner demo checks on deployed hosts.

## Findings

* API tag 25d1bd3b4 (head) Healthy; hardening enforced on 3 apps and 5 jobs; preflight 14 pass, 3 fail, 2 unavailable.
* Fails: job-live-simulator (tag demo-0e6bd31bdaf4, executions Failed since 21:52 UTC; another worker's job, #2636 fix not deployed), build commit unknown (image built without ZF_BUILD_COMMIT).
* Probes: sensor 30 of 30 200; gauges meter elements; consent toggles; chat routing 7 POSTs all 200. App never reaches networkidle now, so probes wait for load.
* Transient: /healthz 7 to 15 s, /api/me 38 s, chat ask 170 s under SQL write-lock contention (shared S0); recovered.
* No defect in src found that this issue owns; no src change.

Evidence: docs/reference/research/issue-2202-live-2026-11-30-r2.md
