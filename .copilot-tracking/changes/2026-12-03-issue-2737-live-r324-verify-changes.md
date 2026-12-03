---
title: Changes record for the issue 2737 live verification of revision 0000324
description: Files added, divergences and the per-criterion proven and unproven table
ms.date: 2026-12-03
---

Refs #2737. Tier: focused (docs and evidence only). No source, workflow, dependency or Dockerfile file changed. No full local gate was run; hosted CI for the exact head is not observed by this worker.

## Changes

* Added `docs/reference/research/issue-2737-live-verify-r324-2026-12-03.md` and `docs/reference/research/2026-12-03-issue-2737-live-verify-r324/` (four screenshots, container log lines, dispatch lines, App Insights counts and trace tree, multi-agent sample, staff grounding summary).
* Updated `docs/reference/README.md` (index row) and `docs/reference/log.md` (entry).
* Added the dated RPI records under `.copilot-tracking/` (research, challenges, plans, details, changes, reviews, rpi-sessions state).

## Divergences and amendments

* None from the plan. Two staff grounding runs were used instead of one to separate a capture artefact (missing citation text) from answer quality; both are reported.
* Azure: only throwaway Foundry evaluator version 9 and two evaluations were created and deleted. No Azure resource was changed.

## Per-criterion table

| Criterion | Status | Evidence |
| --- | --- | --- |
| #2774 isolation-reason fix live on revision 0000324 | Proven | No `isolation-withheld` on 6 chat, 6 SG and 6 API calls; revision and image tag |
| Six staff grounding items vs baseline 2 of 6 | Unproven (below baseline) | 1 of 6 with full citation text, 0 of 6 with ids only; indicative capture |
| Multi-agent question and withhold reasons | Proven | 0148 merged answer; 0122 withheld once with `reference-contract`, 3 of 3 fresh-thread answers |
| Safety-case question and withhold reasons | Proven | Answered on 0122 and 0148, no withhold |
| App Insights traces for the chat | Proven | Per-agent `invoke_agent` and `chat` spans, no 4xx or 5xx requests |
| C1 Longer conversations (live) | Partly proven | 2 of 100 questions live; 30+ not asked |
| C2 Several sub-agents per question | Proven on 0148, intermittent on 0122 | See note |
| C3 Caps raised, guards kept | Partly proven | 2 calls under the cap, guards ran; limit edge not exercised |
| C4 Telemetry kept | Proven | Span tree |
| C5 Failed live calls explained | Proven | First note and `liability-unknown` analysis |
| C6 Original failure cause fixed live | Proven for `authority-unknown`; `liability-unknown` holds remain | Zero `authority-unknown` or `financial-held` since 09:32:30Z; 7 failed chat spans |
| C7 Tests and ruff | Not applicable | No source change |
