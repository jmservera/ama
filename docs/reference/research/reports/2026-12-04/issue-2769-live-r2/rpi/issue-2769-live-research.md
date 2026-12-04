---
title: Issue 2769 live r2 research
ms.date: 2026-12-04
---

Disposition: executed (reuse of in-repo evidence plus fresh live check). Planning Readiness: Ready.

## Findings

* Issue #2769 ("UX: reduce text in individual case tabs") has no checkbox list. Its implicit criteria: C1 review with the UX UI designer agent and design-taste-frontend skill; C2 case tabs carry less text; C3 keep WCAG, plain-language and Fluent 2 constraints; C4 test live with the demo user; C5 do not break chat relaxations, telemetry, isolation.
* HEAD (62c8cea32a) has no commit for #2769. Sibling branch test/code-live-20261204T210146Z has one unmerged commit, 35f81472e4, folding the Source and handoff routing lines of `workSummary` into a closed `details` on the Overview, Blockers and History tabs. It applies cleanly to HEAD.
* Prior live measurement (ZF-2025-0031, 1440x900): Overview 140 to 117 words, Blockers 919 to 679, History 260 to 237. Resident (907), Quality (615) and AI assistance (682) are unchanged.
* The design-taste-frontend skill excludes app screens; the repo web guidance directs the redesign skill plus the Fluent 2, WCAG and content-standard documents.

## Decision

Reuse the change (small, native disclosure, no new colour) and re-verify it with tests and a fresh live probe; record what stays unproven.
