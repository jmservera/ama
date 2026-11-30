---
title: Issue 2618 review
ms.date: 2026-11-30
---

## Execution and outcome

Review executed once after implementation. Outcome: conformant for the constructed-fixture demo
with routed follow-ups below. Boundary assessed: the working tree diff on branch
`test/decision-gap-check-live-20261130T135842Z` against `main`, plus the Azure deployment.
Refs #2618.

## Findings

* Read-only: `gap_check.run` never writes cases, documents or checklists; a test asserts it.
* Abstain paths cover release problems, a disabled task, holds, consent, 429, transport errors and
  malformed answers; each returns the manual route.
* The task is disabled by default and activates only under the demo switch; the release record is
  bounded and grants no live reliance.
* ZF_ASSIST limits and tracing are untouched.
* Web changes use a native button and a polite status region; accessibility baseline and content
  standard tests pass. No full `file:line` guideline sweep and no browser run were performed.
* A first live probe with the `cognitiveservices` audience failed with 401; the `ai.azure.com`
  audience works and is encoded in the client.
* The `az account clear` incident is disclosed in the changes record.

## Routed follow-ups

* Live app proof needs an image build and deploy, outside this task (no push allowed).
* Capacity 1 rate-limits fast; raise capacity or add retry before any wider demo.
* Playwright proof of the document panel and chat for a later task.
* Thresholds 0.8 and 0.2 are unapproved proposals.
