# Changes, issue 2781 live (2026-12-04)

Status: complete. Tier: focused (scripts/demo only; no src change); rpi-checks --all not run; hosted CI is the per-PR gate. Refs #2781.

## Changes

* scripts/demo/check_demo_baseline.py: required row "gap check reads only the seeded EPC and Survey files" (model-readable documents on ZF-2025-0031 without the seed marker fail, ids listed).
* scripts/demo/test_check_demo_baseline.py: test_unseeded_readable_file_fails_gap_check_row.
* docs/reference/research/issue-2781-live-2026-12-04.md plus scripts and evidence folder (no secrets).
* Sequence note: the patch was written during research, parked, and re-applied after implement-start; the witness qualifies this.

## Validation

* ruff format --check and ruff check (line length 100): pass. scripts/demo unittest: 26 pass.
* Live check after the fix: 17 PASS, 1 FAIL (the new row names d78aded7c24a and 6616033a6c34), 3 BLOCKED, 2 NOT RUN (--skip-deployment). Full check before: 33 PASS, 0 FAIL.
* Not run: src suites (no src change), hosted CI (nothing pushed).
* Azure: no resource created or changed; session cookie deleted; one gap-check POST (3 model calls), case unchanged.

## Per-criterion table

| Id | Criterion | Status | Evidence or reason |
| --- | --- | --- | --- |
| C1 | Spec with entity, field, value, beat | Proven | docs/capstone/demo/demo-baseline.md |
| C2 | ZF-2025-0031 values live | Proven except gap-check output | Check rows PASS; live gap check says Design likely present, contradicting the spec |
| C2b | Gap-check abstain fallback | Unproven live | Model answered; abstain path not exercised |
| C3 | ZF-2025-0029 resident choices unchecked | Proven live | Resident app read, both unchecked |
| C4 | Cohort 10/10, 0030 fresh, 0355 | Proven live | Check PASS |
| C4b | Consent expiry after 14 December | Proven by SQL job of 2786 (04:59 UTC) | Window end 2029-01-01; check row BLOCKED (no API) |
| C5 | Law store 16 sources, 1,313 provisions | Proven live | Check PASS |
| C6 | Release validity, no automatic re-issue | Proven by SQL job of 2786 | Expiry 2028-12-31 |
| C7 | assistant_events and Foundry traces never deleted | Proven as decision | Append-only ledger |
| C8 | Portfolio figure | Generator proven; live partial | N 71 live; X live for Aadi's 133 cases only (45, 29); full X unreadable |
| C9 | Option (b) time values | Proven | Check PASS |
| C10 | [confirm] items resolved | Proven | 3 December note |
| C11 | Live baseline met | Not met | 1 FAIL: stray readable files on ZF-2025-0031; removal needs the SQL principal and owner approval |
| C12 | 09:00 UTC rerun on 14 December | Unproven | Future |
