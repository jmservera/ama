---
title: Issue 2772 live proof research
date: 2026-12-03
task: issue-2772-proof
---

## Scope

Issue #2772 lists no checkbox acceptance criteria. The earlier merged work (#2778) derived AC1 to AC7 and proved AC6 and AC7 only locally, because it believed the deployed revision lacked the change.

## Evidence found

* `az containerapp show -g ama -n ca-cutover-test-demo-api` reports image `zava-forward-api:b7403a68d`, which is the current `main` head and a descendant of `3be846a2e0` (the split). The deployed revision therefore should contain the change, so live proof is now possible.
* Existing proof note: `docs/reference/research/issue-2772-specialist-screens-split-2026-12-03.md`.

## Plan inputs

* Prove AC1 to AC4 and AC6 on the live host with Playwright, sign-in read at runtime from the test-user files (never printed).
* AC7: live chat and telemetry not re-probed unless cheap; record what ran.
* Dispositions: Research executed. Planning Readiness: Ready.
