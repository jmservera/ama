# Changes: issue 2781

Tier: focused (documentation only). No src, workflow, manifest or Dockerfile change.

## Files

* docs/capstone/demo/demo-baseline.md (new): the baseline spec.
* docs/reference/research/issue-2781-live-2026-12-03.md, plus probe_readonly.py and result-summary.json (new): evidence.
* docs/reference/README.md, docs/reference/log.md, docs/capstone/demo/runbook.md: index row, log entry, pointer.

Note: the spec and evidence files were drafted before this record was persisted; no src file was edited.

## Per-criterion table

| Id | Criterion | Status |
| --- | --- | --- |
| C1 | Single-source spec exists | Proven |
| C2 | Aadi Kapoor and ZF-2025-0031 values | Specified; live drift on Design, Consent, funding status, next action, AI suggestions (unproven live) |
| C3 | ZF-2025-0029 resident choices unchecked | Specified; live unproven (no resident sign-in) |
| C4 | Sensor cohort mix, expiry 2026-12-21, 0030 fresh, 0355 | Specified; live unproven (expiry 2026-12-04, readings stale) |
| C5 | Law store 16 sources, 1,313 provisions | Proven locally; live unproven |
| C6 | Release validity, no automatic re-issue | Specified; validity unproven (private SQL) |
| C7 | assistant_events checkpoint, traces never deleted | Proven as decision |
| C8 | Portfolio figure N 71, X 39, incl 0031 | Proven against generator; live X unproven |
| C9 | Option (b) time values | Proven as specification |
| C10 | [confirm] items resolved against generator | Proven |
| C11 | Live apply | Not in scope; coordinator runs it |

Follow-ups: demo_consent_mix needs a window-end override to reach 2026-12-21 before 2026-12-08; reset ZF-2025-0031 evidence and next action by compensating change.
