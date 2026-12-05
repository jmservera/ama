# Changes 2026-12-04: issue 2737 live

Tier: FULL (src change). The coordinator runs the full gate; this worker ran targeted tests only.

## Files

* src/core/src/zava_forward/core/chat_panel.py: `consulted_unusable` flag; a multi-agent turn with no usable sub-agent answer takes the ungrounded path (cited case-rules answer, agents named) instead of a bare contract withhold.
* src/api/tests/test_chat_panel.py: new test `test_no_usable_sub_agent_reply_falls_back_to_the_recorded_case_rules` (fails without the fix).
* docs/reference/research/2026-12-04-issue-2737-live-r346.md and evidence folder; docs/reference/README.md; docs/reference/log.md.

## Validation

api test_chat_panel 87 OK (1 skipped); core test_chat_panel 81 OK; core test_reference_grounding 44 OK; ruff check and format clean; mypy api clean; mypy core 3 pre-existing errors. No Azure change, nothing deployed, no throwaway resource.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| C1 Longer conversations | Partly proven live | 20 model-backed questions, counter exact; 100 cap unit-proven here (live on r345 branch only); `input-limit` fallback on long history |
| C2 Several sub-agents per question | Proven live | 8 of 8 routed to two agents |
| C3 Caps raised, guards kept | Partly proven | Unit tests; call-limit edge not live |
| C4 Telemetry kept | Proven | `invoke_agent` per sub-agent |
| C5 Failed live calls explained | Partly proven | Provider cause not separated from background scanner holds |
| C6 Failure cause fixed live | Unproven | Deploy not authorised |
| C7 Tests, ruff, local commit | Proven | Above |
| 0122 empty-reply withhold | Reproduced 2 of 4 live; fixed locally, not deployed | Unit test |
| Cause of empty sub-agent reply | Unproven | Raw text not logged |
| 100 model-backed questions in one thread | Unproven | `input-limit`, time, cost |
| Test threads removed | Not done | Synthetic demo data |
