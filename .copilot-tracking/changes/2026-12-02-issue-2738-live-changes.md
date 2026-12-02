---
title: Issue 2738 changes
ms.date: 2026-12-02
---

# Changes

Tier FULL (src change; basis: web UI source edited). Local targeted validation only; `rpi-checks.py --all` not run (coordinator owns the gate).

## Files

* `src/api/src/zava_forward/api/web/chat.js`: alerts panel loses the plain-language toggle and role notes block; root class `card regulatory plain-language`; prefix removed from alerts copy; `regulatorySources(citations, withPrefix = true)`; AI-generated notice added.
* `src/api/src/zava_forward/api/web/style.css`: `.regulatory-ai-notice` spacing.
* Tests updated: `test_accessibility_baseline` (plus regression `test_alerts_panel_has_no_checkbox_notes_block_or_prefix_and_always_shows_explanations`), `test_content_standard` (plus `test_alerts_panel_explanations_are_unprefixed_and_labelled_ai_generated`), `test_alert_chat_plain_language_noncolour_215`, `test_alert_chat_role_wcag_plain_matrix`, `test_regulatory_a11y_cues`, `test_alert_chat_citation_source_attribution_215`, `test_alert_chat_escape_disclosure_semantics`, `test_regulatory_chat_live_region_semantics`.
* `src/api/checks/regulatory_ux_check.py`: browser harness asserts the absence of the toggle, notes and prefix, the AI notice, and keeps role notes in the lookup panel.
* Evidence: `docs/reference/research/issue-2738-alerts-ai-notice-2026-12-02.md` and its folder; index and log updated.

## Divergences and amendments

* The issue body lists no acceptance criteria; the owner goal is used (AC1-AC7).
* A draft of the chat.js edit preceded the implement-start witness and was reverted before it; the final edit followed it. The witness recorded the dirty evidence folder as "already dirty".
* Plan C3 rejected: the lookup panel keeps its toggle and notes (out of scope).

## Validation

* 55 `src/api` test modules that read `chat.js`/`style.css`: 767 pass, 1 skipped.
* `regulatory_ux_check.py`: pass (21 states); axe not run.
* `src/core` `test_telemetry*`: 26 pass, 2 pre-existing errors (missing `opentelemetry.exporter`), identical without the change.
* ruff check/format and `mypy` in `src/api`: clean. Scenario-manifest recipe hash unaffected (no workbench browser-check script changed).

## Acceptance criteria

| # | Criterion | Status | Evidence |
| --- | --- | --- | --- |
| AC1 | Plain-language checkbox removed from the alerts panel | Proven locally; unproven live | Live baseline had it (live-before.json); local-after.json checkbox_count 0; new regression tests |
| AC2 | Programme/legal/compliance/DPO notes block removed from the alerts panel | Proven locally; unproven live | guidance_block_count 0, no DPO text; harness role loop |
| AC3 | Alerts and explanation always shown | Proven locally | visible_explanations 2; empty-state explanation visible; harness |
| AC4 | No "In plain words:" prefix in the alerts panel | Proven locally | in_plain_words_count 0; content test |
| AC5 | Short notice that the explanation is AI generated, only that added | Proven locally | ai_notice_count 1, visible; content test limits it to 6 words |
| AC6 | Accessibility/content tests updated (test_accessibility_baseline, test_content_standard) | Proven | 767 tests pass |
| AC7 | Telemetry keeps working (invoke_agent spans, model, tokens) | Proven by non-change plus tests; live not re-queried | no src/core change; test_telemetry (pre-existing 2 env errors) and api test_chat_panel pass |
| AC8 | Live demo shows the change | Unproven | needs image build and revision deploy, not authorised here |
