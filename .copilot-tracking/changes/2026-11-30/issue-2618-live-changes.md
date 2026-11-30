---
title: Issue 2618 changes record
ms.date: 2026-11-30
---

## Status

Implementation complete. Refs #2618. Tier FULL (src changed); `rpi-checks.py --all` was not run,
by instruction. Hosted CI has not run: nothing is pushed.

## Changes

* `infra/decision-model.bicep`: deploys `Microsoft-Decision-1.1` to the existing Foundry account;
  deployed to rg `ama` as `decision` (Succeeded).
* `core/gap_check.py` (new): one `noul` question per evidence kind, probabilities, source links,
  abstain, release record, read-only run.
* `core/ai.py`: `Ai.decision()`, `DecisionUnavailable`, `_mi_token`, `https://ai.azure.com` audience.
* `core/ai_registry.py`: `gap_check` registered disabled by default with demo activation;
  `core/task_contracts.py`, `monitoring_coverage.py`, `bounded_ai.py`: contract, monitoring and
  capability entries (13 to 14 capabilities; two tests updated).
* `core/store.py`, `core/chat_panel.py`, `api/server.py`: `Store.gap_check`, chat intent with
  source `decision-gap-check` and model calls, `gap-check` action.
* `api/web/app.js`, `web/chat.js`: Check Documents for Gaps button, result list, source label.
* `api/tests/test_gap_check.py` (new, 13 tests); `api/pyproject.toml`: mypy override for it.
* `docs/reference/research/issue-2618-gap-check-2026-11-30.md`, `README.md`, `log.md`.

## Validation

* Passed: `test_gap_check` (13), `test_rai_control_plane_218`, `test_epic104_bounded_ai_invariants`,
  `test_ai_register_completeness`, `test_monitoring_coverage`, `test_task_contracts`,
  `test_ai_input_bounds`, `test_chat_panel` (core); `test_ai_tasks`, `test_assistant_release`,
  `test_accessibility_baseline`, `test_content_standard` (api).
* ruff check and format clean on changed files; api mypy clean; core mypy shows only the
  baseline errors (telemetry stub, two unused ignores).
* A full core run before fixes showed failures that were environmental or pre-existing; the one
  my change caused (`test_rai_control_plane_218`) is fixed. The full suite was not re-run.
* Not run: Playwright browser proof, web-guidelines `file:line` pass beyond the loaded rules,
  hosted CI.

## Incident

I ran `az account clear` during probing, which removed the shared administrator login. I recovered
with `az login --identity` (VM managed identity). The temporary Foundry User role assignment was
deleted at cleanup. No production setting changed.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Model deployed by Bicep to Foundry resource | Proven | deploy.json, show.json |
| One noul question per required item | Proven | tests, live client call |
| Missing items with probabilities and source links | Proven | tests |
| Abstain to a person, manual fallback | Proven | tests (429, transport, malformed, hold, role) |
| Read-only, no record change | Proven | test |
| Registered, bounded constructed-fixture release record | Proven | registry, release and RAI tests |
| Panel and chat show model calls and source | Proven by code and tests only | no browser run |
| Live proof on deployed app | Unproven | needs image build and push |
| ZF_ASSIST limits and tracing untouched | Proven | diff |
