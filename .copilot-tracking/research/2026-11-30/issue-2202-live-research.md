# Research: issue 2202 remaining criteria (opened 2026-11-30)

Status: open. Unticked: (2) revisions Running and Healthy, hardening enforced with rollback noted, agents-app difference explained; (3) owner demo checks on deployed hosts.
Disposition: executed. Evidence is gathered in docs/reference/research/ (note named in the changes record).

## Findings

* Disposition executed; Planning Readiness Ready. Prior passes (2026-11-22 to 2026-11-29) proved most criteria; probes are reusable.
* Live read: revisions Healthy, hardening enforced on 3 apps and 5 jobs, probes pass, no chat 400 (audit-retry fix deployed in tag 8ab218340).
* Defect: tools/demo_preflight.py FAILed commit-tagged API and resident images (digest-only check). Tooling, focused tier.
* Transient: one 90 s chat Send stall under SQL write-lock contention; recovered.
* Unproven: rollback drill, job image provenance, SQL counts.
Evidence: docs/reference/research/issue-2202-live-2026-11-30.md
