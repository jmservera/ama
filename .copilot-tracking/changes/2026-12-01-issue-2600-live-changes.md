# Changes: issue 2600 live (2026-12-01)

Tier: FULL classification (src change); targeted checks only, no `rpi-checks.py --all`.

## Planned files

* `src/core/src/zava_forward/core/continuity.py`, `src/core/tests/test_demo_owner_override.py`.
* `docs/reference/research/issue-2600-live-provisioning-2026-12-01.md`, `docs/reference/README.md`, `docs/reference/log.md`, `docs/capstone/demo/runbook.md`.

## Live actions (synthetic demo, rg ama)

* Uploaded `demo-assessment-ZF-2025-0031.txt` (synthetic_safe) to ZF-2025-0031 as the Programme Manager test user. No release rows, roles, Azure resources or secrets changed. No throwaway Azure resource was created.

## Changes made

* `continuity.py`: `continuity_publish` no longer quarantines a model result because of an open suspension when the owner override (`demo_owner_override()`) is set. A suspension epoch change still quarantines.
* `test_demo_owner_override.py`: new test for publish under the override and quarantine across an epoch.
* `docs/capstone/demo/runbook.md` priority row edited; `docs/capstone/pitch/speaker-script.md` regenerated with `tools/capstone/Invoke-Capstone.ps1 -Action Build`; `docs/capstone/source/validation.json` `runbook_sha256` updated.
* Research note, index row and log entry added under `docs/reference/`.

## Divergence

* No new release rows were provisioned: `demo-2600-2026-11-30` releases already exist live for all four tasks (provenance unknown). The blocker was publish quarantine, not admission.

## Validation run

* Override tests 3 OK; core `-k continuity` 10 OK; core `-k release` 81 OK; API `test_operator_suspension` and `test_continuity` 50 OK; `ruff check` clean; mypy clean in touched files (6 pre-existing errors elsewhere); `python3 -m tools.test_capstone_pitch_docs` 19 OK.
* Not run: hosted CI, full gate, deploy of the fix, UI checks, `rpi-checks.py --all`.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Four tasks dispatch to the model with valid releases | Proven | Live dispatch with token counts per task, research note |
| AI text shown to the user (Allow AI suggestions) | Unproven | Needs the fix deployed (new image and revision); priority also fails output validation (separate follow-up) |
| Role decision for briefing/read_document | Proven | Unchanged from the 2026-11-30 loop |
| Read with AI reaches the model | Proven for dispatch (248 tokens) | Shown text unproven until deploy |
| Telemetry spans | Proven | AppRequests 1510, AppDependencies 2081 in 30 minutes, `invoke_agent` names |
| Named approver for legacy-class releases | Unproven | No named approver for the demo; admission not bypassed |
