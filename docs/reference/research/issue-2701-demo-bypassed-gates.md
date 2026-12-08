---
title: Issue 2701 demo profile gates and what the customer must decide
description: Every approval, release or activation gate that blocks a demo feature, which ones the demo profile bypasses, and the post-demo decision for each, ready for a decisions slide
ms.date: 2026-12-02
---

Scope: synthetic desktop demo (`ZF_DEPLOYMENT_PROFILE=demo` exactly). Refs #2701. The code change is `zava_forward.core.demo_release.admit_demo_traffic`, called by the assistants service at start-up and on a denied admission. Any other profile value, or none, behaves as before. `gh issue view 2701` was blocked by the API rate limit on 2026-12-02, so the goal text of the worker brief was the issue source.

## What the panel showed

The Quality evidence suggestion on ZF-2025-0031 showed `release-denied: no approved release matches (prompt_version, data_version). Owner: RAI task owner not appointed (OQ-017)` and `Accept unavailable`. `Service.admission` found no `assistant_releases` row whose bound versions matched `runtime_binding`, so the proposal was not actionable. The `Accept unavailable` copy follows from that state (web `assistants.js`, `app.js`), so it is not a separate gate.

## Bypassed gates

| Gate | Where | Why it blocked the demo | Demo behaviour | Customer decision after the demo |
| --- | --- | --- | --- | --- |
| Release admission for the assistants (Quality evidence, funding, stock and others) | `assistants.Service.admission`, `assistant_release.assessment` | No release row matched the current prompt and data version | The demo profile records a 7 day release bound to the build's current versions, at start-up and again if a denial appears; a matching release is never superseded | Who may approve a live release per task, the evaluation evidence they need and the expiry policy |
| Release admission for the retained legacy tasks (priority, funding draft, briefing, read document, message) | `sqlstore.release_assessment` | Needed an operator to supply approver and id | Same helper covers them when no matching release exists | Same as above |
| RAI task owner not appointed (OQ-017) | `assistant_release.OWNER`, `rai_control_plane.validate_live_task_approval` | Live admission needs a named human approver and approval id | Releases carry the named stand-in `Demo release owner (stands in for the unappointed RAI task owner)` and id `DEMO-PROFILE-RELEASE-2701`; it grants no live authority | Appoint the named RAI task owner and approvers (OQ-017) |
| Unapproved monitoring thresholds | `monitoring_coverage.check_monitoring_declaration` (live) | Thresholds need a named approver | Declared thresholds are stamped with the demo stand-in approver | Approve the alert limits and minimum samples for each task |
| Residual risk acceptance and evaluation summary | `rai_release.frozen_evaluation`, `record` | A record needs `Accept` and a frozen `Pass` summary | Records state constructed synthetic evidence only and no real evaluation | Accept residual risk per task and commission the real evaluation |
| Accept unavailable | `assistants.js`, `app.js` | Follows from a non-actionable proposal | Clears once admitted; it still appears for stale or unverified sources | None, it is a human-review control |

## Gates already demo-scoped before this change, left as they are

| Gate | Where | Customer decision after the demo |
| --- | --- | --- |
| Chat activation not approved | `ai_registry.demo_activation_honoured`, `ZF_CHAT_DEMO_ACTIVATION` | DPO and Legal review and RAI approval of the chat task |
| Continuity suspension hold | `continuity.demo_owner_override` | Who may suspend and restart AI use, and the restart criteria |
| Sensor readings sent to the model | `ai.demo_sensor_dispatch` | Whether retained readings may ever reach a model |
| Quality scheduling and Held form download | `ZF_ASSIST_QUALITY_DEMO_SCHEDULE`, `ZF_FORM_HELD_DOWNLOAD` | Scope and consent for scheduled Quality runs and for downloads |

## Gates that stay, by design

* Visible notices: every proposal keeps `AI suggestion, not approved` and the demo disclaimers.
* Human review: accepting, sending, booking, paying and signing off remain with a person; the release grants bounded proposals only.
* Budget limits per release (200 calls, 1,000,000 tokens), role scope and the hazard, consent and freshness checks are unchanged.
* Human review effectiveness and RAI readiness reports still show OQ-017 sign-off as outstanding; they do not block a feature.

## Proof, per criterion

| Criterion | Status | Evidence |
| --- | --- | --- |
| Demo profile admits the current prompt and data version | Proven locally | `api/tests/test_assistant_release.py::test_demo_profile_admits_synthetic_traffic_with_a_named_placeholder_owner` asserts admission and the bound versions |
| Placeholder owner is named and no release is superseded | Proven locally | Same file, `test_demo_profile_does_not_supersede_a_matching_release_or_widen_to_other_values`; `core/tests/test_demo_release.py` |
| Production behaviour unchanged | Proven locally | Same tests assert unset, `production`, `Demo` and `demo ` still deny with the OQ-017 owner and write no row |
| Notices stay and nothing is sent, booked, paid or signed off | Proven by design and unchanged code | No web or domain-write file changed; records grant bounded proposals only |
| Panel on ZF-2025-0031 shows the proposal live | Unproven for the deployed demo | The branch is not pushed or built, so the live app still runs the previous image; deploying needs an owner-run image release |
| Decisions table for a slide | Proven | This note |
