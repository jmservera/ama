---
title: Issue 2736 withhold-diag changes
ms.date: 2026-12-03
---

Task 2736-withhold-diag. Tier FULL (src change; the coordinator runs the gate; `rpi-checks.py --all` not run by this worker).

## Changes

* `src/core/src/zava_forward/core/chat_panel.py`: `withhold_diagnostic()` helper; receipt key `withhold_diagnostic` and extra `chat-withheld` log fields (`unsupported`, `classes`, `guard`, `reply_chars`, `out_tokens`); `ref_meta` and a typed `reference` block on regulatory citations; `none` instead of `-` for isolation placeholders.
* `src/core/src/zava_forward/core/chat_isolation.py`: two `"-"` return placeholders of `withheld_match` changed to `"none"` (the log filter redacts `-`).
* `src/core/tests/test_reference_grounding.py`: four regression tests.
* `docs/reference/research/issue-2736-withhold-diag-2026-12-03.md`, `docs/reference/README.md`, `docs/reference/log.md`.

## Validation

* Core: 213 chat, reference, diagnostics and routing tests OK; `ruff check` clean; `mypy` 3 baseline errors (missing telemetry packages, unchanged; `tests.test_telemetry` also errors without the change).
* API: 102 chat tests OK (1 skipped). Agents: `tests.test_chat_eval` OK.
* Live: SG-005 asked 6 times as the test user on revision 0000321: 6 of 6 `isolation-withheld`.

## Divergences

* `chat_isolation.py` was touched (two placeholder strings) although the plan named only `chat_panel.py`; the live log showed `gate=<withheld>` because `-` is redacted. No gate logic changed.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| Non-sensitive diagnostic (gate, token count) retained for withholds | Proven locally | Tests in `test_reference_grounding.py`; no reply text or token value present |
| Diagnostic visible in live logs | Unproven | Needs a deploy; not done by this worker |
| Typed citation metadata (version, hash, authority) | Proven locally | `reference` block test; live check needs the deploy |
| `unsupported_claims`, isolation gates, frozen prompts untouched | Proven | Diff review |
| Intermittent SG-005 unsupported-status and guard withholds diagnosed | Unproven | Live SG-005 is 6 of 6 `isolation-withheld` now |
| Staff grounding improves live | Unproven | Needs a deploy and external judge rerun |
| Throwaway Azure resources deleted | Proven (none created) | Temporary probe script removed |
