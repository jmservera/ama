# Changes: issue 2600

Tier: FULL classification (src code changed); only targeted checks run, never `rpi-checks.py --all` (coordinator owns the gate).

## Files

* `src/core/src/zava_forward/core/demo_release.py` (new): bounded release builder routed through `assistant_release.record`.
* `src/core/tests/test_demo_release.py` (new): 6 focused tests.
* `src/core/pyproject.toml`: mypy override for the new module and test (calls untyped siblings).
* `docs/reference/research/issue-2600-release-records-live-2026-11-30.md` (new), `README.md` index, `log.md`.
* `docs/capstone/demo/runbook.md`, `source/validation.json` (OTLP blocker removed, runbook hash), `pitch/speaker-script.md` (regenerated with `Invoke-Capstone.ps1 -Action Build`).

## Divergence

The issue asks for constructed-fixture records that dispatch live. Live admission requires `actual` evidence class with a named human approver and OQ-017 approval id, so constructed-fixture records are denied by design. No fabricated approval was made and no live row written; the builder requires the human inputs.

## Validation

* `PYTHONPATH=src:tests python3 -m unittest tests/test_demo_release.py`: 6 OK; core `-k release`: 81 OK (6 skipped).
* `ruff check`, `ruff format --isolated --line-length 100 --check` on new files: pass. `python3 -m mypy` in src/core: no errors in new files; 3 pre-existing errors (missing opentelemetry stubs locally, device_provision unused ignore).
* `python3 -m tools.test_capstone_pitch_docs`: 19 OK.
* Not run: hosted CI, full local gate, web UI checks (no web files changed), Playwright (no UI change; live dispatch blocked).

## Per-criterion table

| Criterion | Status | Evidence |
|---|---|---|
| Four tasks dispatch to the model live | Unproven | Needs named approver and approval id (OQ-017); builder and tests ready, nothing written to live SQL |
| Role decision recorded | Proven | PM not added; evidence note and runbook |
| Read with AI reaches the model | Unproven | Needs active read_document release, permitted role, synthetic_safe document |
| Spans visible in appi-cutover-test | Proven | AppRequests 669, AppDependencies 1001 on 2026-11-30, content-free names (evidence note) |
