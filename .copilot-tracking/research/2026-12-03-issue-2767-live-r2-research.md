---
title: Issue 2767 research, pass 2
ms.date: 2026-12-03
---

Refs #2767. Disposition: executed. Planning Readiness: Ready.

## Context

Pass 1 (merged in #2776) proved C1a to C5 locally and left C1c (seed on the live demo) and C6 (behaviour on the live app) unproven. Owner decisions 2026-11-18 now authorise live Azure for the synthetic demo. The live app `ca-cutover-test-demo-api` already runs image `8ebc88b9a` (the merged code), so C6 is testable without a redeploy.

## Findings

* Live seed: `inspect` through `az containerapp exec` reported 670 owned cases, 268 gap cases, 2546 files to write. `apply` wrote 2546 files; a second `inspect` reported 0 to seed (idempotent). 268 of 670 is 40% with gaps.
* Live gap check on seeded cases: the real model reads the seeded text files and marks missing Design or Consent on gap cases; 2 of 5 sampled cases got no model answer (Azure OpenAI 429, rate limited), recorded as an external capacity limit.
* Live upload then automatic analysis: the UI region shows the AI summary without a click.
* Defect found: the app runs 2 replicas (scale 0 to 4). `DocAnalysis.view` reports a pending document as `interrupted` when it has no job in the serving process. A poll that lands on the other replica therefore shows `interrupted` while the real job is still running (observed 27 s after upload; the UI then never shows the result). The same would happen on any multi-replica deployment.
* Upload took 6 to 26 s on the live app against 0.3 s locally. Scheduling is constant time, so the latency is in storing and scanning the file, not in the analysis; not changed here.

## Decision

Fix `view` so that `interrupted` is reported only when a pending analysis is older than a staleness limit (15 minutes), not when the job is merely absent from this process. Keep the local-job shortcut for fresh work.
