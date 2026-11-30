---
title: Decision 1.1 gap_check in the capstone Tokenomics story (Refs #2623)
ms.date: 2026-11-30
---

## Scope

Issue #2623 has no tick boxes; its criteria are the sentences of the request. The change is
documentation and generated pitch material only, for the synthetic demo, desktop only. It builds on
the open PR #2622 (issue #2618) and brings only its research note,
[issue-2618-gap-check-2026-11-30.md](./issue-2618-gap-check-2026-11-30.md), not its `src/` files.
No Azure resource was created or changed by this task, so no throwaway resource exists. Tier:
focused (no `src/` change).

## What changed

* `docs/capstone/source/slides.json`: B27 spoken step (45 s to 55 s) says: rules first with no
  tokens, a small typed decision model for yes/no document questions (a probability, never prose,
  four questions per document, one measured call of 44 tokens), chat for narrative, cost unknown.
  The B27 DOCUMENT JUDGING card reads "Rules first; small decision model for yes/no checks." B27
  notes and B26 answer carry the same point and its limits. S18 35 s to 30 s and B28 60 s to 55 s.
* `speaker-script.md` and `questions-and-answers.md` regenerated with
  `tools/capstone/Invoke-Capstone.ps1 -Action Build` (PowerShell 7 on Linux); the PPTX in
  `docs/capstone/deck/` is that build output, not hand edited. Receipt hashes in `validation.json`
  updated.
* `tokenomics-model-tier-comparison.md`, `tokenomics-placement-draft.md`,
  `tokenomics-rehearsal-notes.md`, the pitch README and the source README updated.

## Evidence quoted

Only figures from the PR #2622 note: one live probe 35 input plus 1 output token; one client call
44 tokens; a rapid second call returned HTTP 429 at capacity 1; four requests per document by
design. Price, accuracy, cost per accepted outcome and any saving stay Unknown.

## Per-criterion result

| Criterion | Result | Evidence |
| --- | --- | --- |
| Main-route Tokenomics feature, theme right model for the right task | Proven | B27 step in `presentation_route.steps`; test run below |
| Typed decision model versus chat model, no prose | Proven (wording); behaviour rests on PR #2622 | Script and B26/B27 notes |
| Measured or evidence-based figures only; Cost Unknown | Proven | Only 35+1 and 44 tokens quoted; no ratio, no price |
| slides.json spoken notes, B27 build text, B26 answer | Proven | `git diff` of `slides.json` |
| B25 answer | Not changed: unproven by design | B25 is one of six protected financial pages; the builder rejects any note change beyond fixed status text (`Protected cost note changed beyond fixed navigation/status corrections: 52`). Changing it needs an owner-approved builder exception |
| Tokenomics pitch pages, script, Q&A updated | Proven | Build output diff limited to B26, B27, B28, S18 and timings |
| 13:00 prepared budget kept | Proven | Route 670 s plus 110 s demo equals 780 s; `test_capstone_pitch_docs.py` passes (19 tests) |
| No hand edit of PPTX; builder used | Proven | `Invoke-Capstone.ps1 Build` reported 56 slides, protected cost evidence verified |
| Delivered PDF and native render receipt | Unproven | Need PowerPoint COM; PDF predates the rebuild and is marked stale in `validation.json` |
| Live proof on the deployed app, Playwright | Unproven | The feature is not deployed (PR #2622 unmerged); no deck change needs a browser proof |
| Agents hosting and tracing untouched | Proven | Diff touches only `docs/` and `.copilot-tracking/` |
