# Issue 2701 research: demo profile release admission gates

Research disposition: executed. Planning Readiness: Ready.
GitHub API rate limit blocked `gh issue view 2701`; the goal text in the worker brief is the issue source. Acceptance criteria are taken from that goal and recorded in the changes record.

## Findings

* `assistants.Service.admission` calls `assistant_release.admission(db, cap, runtime_binding(cap, ai), now, live=isinstance(ai, Ai))`. With no `assistant_releases` row matching the binding (including `prompt_version` and `data_version`) the denial text is "no approved release matches (...)" plus `OWNER` ("RAI task owner not appointed (OQ-017 ...)"), and `body["release_denial"]` makes `display_state` `release-denied` and `actionable` false (assistants.py, `body["release_denial"]`).
* Legacy tasks (priority, funding_draft, briefing, read_document) use `sqlstore.release_assessment` and already have a builder, `demo_release.provision` (issue 2600), which is not wired to any startup path and needs an operator to supply approver and id.
* Quality evidence (the capability on ZF-2025-0031) is in `assistants.REGISTRY` and is not covered by `demo_release.TASKS`, so nothing provisions it.
* Live admission rules (`rai_release.missing_binding`, `rai_control_plane.valid_named_human_approver`, `monitoring_coverage` thresholds) need a named human approver, approval id and approved thresholds; `rel.record` enforces them, so a demo release built through it must carry a named demo owner.
* Already demo-gated: chat (`ai_registry.demo_activation_honoured`, activation `ZF_CHAT_DEMO_ACTIVATION`), continuity owner override (`continuity.demo_owner_override`), sensor dispatch (`ai.demo_sensor_dispatch`), Quality scheduling (`ZF_ASSIST_QUALITY_DEMO_SCHEDULE`), Held form download.
* The web copy "Accept unavailable" is a consequence of non-actionable state (assistants.js, app.js), not a separate gate; with an admitted release it only remains when the proposal is stale or unverified.

## Decision

Add `demo_release.admit_demo_traffic` and call it from the assistants service at start-up and lazily on a denied admission, only when `ZF_DEPLOYMENT_PROFILE=demo`. It records bounded (7 day) releases through `rel.record` for the build's current bindings, with a named demo placeholder owner. Production (any other profile value) is untouched.

## Live proof boundary

Live Azure and the demo app are reachable only through the deployed image; this branch is not deployed (no push, no image build). Live criteria are therefore proven locally and the live state is recorded as unproven for this branch.
