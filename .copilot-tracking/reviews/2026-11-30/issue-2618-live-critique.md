---
title: Issue 2618 plan critique (single pass)
ms.date: 2026-11-30
---

## Execution

Executed once on the final-candidate plan. Verdict: proceed with amendments, applied directly.

## Findings and dispositions

* Token audience: the existing `Ai.SCOPE` returns 401 on systemone (probed live). The plan uses a
  separate `https://ai.azure.com` audience. Applied.
* Rate limit: capacity 1 returns 429 quickly. Every transport error and 429 abstains; no retry loop.
  Applied.
* Release record: SQL release tables only cover LEGACY tasks, so an in-process constructed-fixture
  record is used and labelled as such; it grants no live reliance. Applied.
* Existing holds: uploaded documents are held in constructed mode unless a derivative exists. The
  gap check reuses `document_model_hold`, so no new bypass. Applied.
* Risk: tests enumerating tasks (register completeness, contracts, monitoring) may need the new
  task listed. Applied to Phase 4.
* Live app proof needs an image build and deploy, which a local-only commit cannot do. Recorded as
  unproven rather than faked.
