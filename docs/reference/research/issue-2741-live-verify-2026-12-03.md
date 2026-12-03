---
title: Issue 2741 live verification on revision 0000313
description: Live check of the deployed demo (main 161be8272) for the My Cases briefing, chat sources, alerts panel, App Insights agent spans and the staff grounding eval, with a per-criterion proven and unproven table
ms.date: 2026-12-03
---

Scope: the synthetic demo only, desktop only, Live Azure authorised for resource group `ama` (owner decisions of 2026-11-18). Refs #2741. No source file changed; no defect was found that justified a code fix in this task (see Findings for the open quality gaps).

## Method and deployment

* Container app `ca-cutover-test-demo-api`, revision `ca-cutover-test-demo-api--0000313`, healthy, 100 percent traffic, image `crcutovertestrzsrg.azurecr.io/zava-forward-api:161be8272`, created 2026-12-03 00:22 UTC. This is `origin/main` at `161be82729` (#2743).
* Playwright (Chromium, 1440 by 900) signed in through Microsoft Entra with the Retrofit Programme Manager test user. Credentials were read at runtime and not printed or stored; output was redacted before saving. Probe scripts stayed outside the repository.
* App Insights was queried with `az monitor log-analytics query` against the workspace in `/tmp/w`.
* The staff grounding eval used the documented flow in `src/agents/evals/staff-grounding-guide.md` in a throwaway virtual environment outside the repository.

## Findings

### My Cases briefing

* No greeting item. The AI briefing returned three statements, none a greeting, and `dropped_uncited` was 1 (the greeting-style statement the shaping code removes). A regex for good morning, afternoon, evening and hello over the statement list found nothing. Screenshot: [briefing-ai.png](./2026-12-03-issue-2741-live-verification/briefing-ai.png).
* Each statement carries `case_refs` and an "Open case" link (for example `#/case/ZF-2025-0122`). Clicking the first link opened that case card.
* Each statement also lists `matched_sources` (record facts found in the case, for example `ZF-2025-0122: Days in stage: 372`), shown under "Found in the case record, not cited by the AI", each with a case link. The counts were 10, 4 and 1 for the three statements.
* Model citations are absent: every AI statement shows "Sources used (0)" and `citations` is empty, and the briefing label reads "Unverified: its sources do not match the case record". The model (`gpt-4.1-nano-2025-04-14`) did not emit accepted citation markers. The UI states this honestly ("The wording did not cite a checked source"), but the wording of the issue, "each item cites its sources", is only met through record-matched sources, not model citations.
* Content is flagged rather than corrected. Statement one says "eight cases ... including" seven addresses, and `unresolved` lists the case ids that do not match; statement two says "no open safety issues" and is flagged `safety issue is not open on the cases named here`. The banner tells the reader not to rely on flagged text. Content varies between calls (a second call returned different statements), so the content check is a sample, not a proof.
* Rules mode (`?mode=workflow`) returns three statements, `source: template`, each with two accepted citations (stage and days in stage) and case references; it has no model call.

### Chat (Employee assistant)

* General question without a case ("What can you help me with in this workspace?"): answered, 8 sources, 1 model call, 2755 tokens. The sources were workflow rules and a `reference/status` item, none of which is a saved document, so no "Read saved document" button applies.
* Safety question "What are the non-compliant safety rules?" in the chat opened on case ZF-2025-0122: answered deterministically (`Model calls: 0`, "Deterministic decision or workflow rule"), 19 sources, three grounded reference documents, and three "Read saved document" buttons, one per grounded document. The same question in the no-case chat was withheld once ("cited sources did not support a stated status or figure", 1 model call, 0 sources), so the deterministic safety path did not apply without a case.
* Funding and blocked question in the case chat: the first wording ("Which funding evidence is missing, and is this case blocked and why?") routed to the Funding evidence agent only (the router needs keywords from two agents; "blocked" is not one). Answered by the model, 1 call, one grounded document, one "Read saved document" button. A second wording ("Which funding claim evidence is missing, and which quality inspection defects block this case?") routed to the Quality and Funding evidence agents but the published answer was the rules fallback ("rules only because the assistant is not available", 0 model calls) with five sources and three "Read saved document" buttons for the three grounded documents.
* General questions inside the case chat were withheld or abstained in all three tries ("What can you help me with here?" withheld twice with different reasons; "Explain what you can do in general terms." abstained, 1 call). General questions in the no-case chat were answered. This is a quality gap in the demo model path, not a source error; it is recorded as a follow-up.
* Every grounded reference document in the answers above had its "Read saved document" button (3 of 3, 1 of 1, 3 of 3). Withheld and abstained answers had no sources.

### Alerts panel

On `#/case/ZF-2025-0122` the "Regulatory alerts for this home" panel (`#regulatory-alerts`) has zero checkboxes and no "Plain-language explanations" label. Screenshot: [alerts-panel.png](./2026-12-03-issue-2741-live-verification/alerts-panel.png). The regulatory chat disclosure (`#regulatory-chat`) is a separate component and still holds its own plain-language checkbox; it is outside the alerts panel and was not part of the check.

### App Insights (last 60 minutes, includes this session's traffic)

| Span | Count | Failed | With model and tokens | Notes |
| --- | --- | --- | --- | --- |
| `invoke_agent general` | 8 | 0 | 5 | the other 3 are rule answers with `zf.model.kind` = `rule` |
| `invoke_agent employee-assistant` | 11 | 0 | 8 | same split |
| `invoke_agent funding-evidence` | 3 | 0 | 3 | model `standard`, provider `azure.ai.openai` |
| `invoke_agent briefing` | 5 | 0 | 3 | the other 2 are rules mode |
| `invoke_agent gap-check` | 7 | 0 | 1 | the 1 is the decision model on ZF-2025-0031 (`microsoft.decision`, 728 input and 8 output tokens, model `decision`); the other 6 abstained with no document, kind `none`, as expected |

Failed calls: over the previous 12 hours, failures by span name were 1602 `chat`, 715 `invoke_agent funding-evidence`, 714 `invoke_agent assessment-preparation`, 171 `invoke_agent works-resident-coordination` and a handful of others, all before the 00:23 UTC deployment; after it there were zero failed dependencies and zero exceptions. The post-deployment window is about 15 minutes of mostly this session's own traffic, so "gone" is shown for that window only.

### Staff grounding eval

* Baseline: `src/agents/evals/staff_grounding_typed_reassessment_v1.json` (2026-12-01): 2 of 6 passed (SG-001 and SG-003), 4 failed; the earlier `staff_grounding_answer_quality_v1.json` baseline: 3 of 6.
* Method: the six baseline questions and skills were asked of the live demo (no case, one sample each, model `gpt-4.1-nano`), prepared with `run_staff_grounding.py prepare`, and judged with `gpt-6.2-sol` through a freshly registered evaluator version (6 judge items per run, two runs, 12 judge items in total; the evaluator version was deleted after results were saved). One false-positive postcode match (`n26th`) was masked in the context before preparation.
* Run 1, response citations as bare ids and source kind (the format the guide says hurts): 0 of 6. Run 2, response citations with full source metadata: 1 of 6 (SG-001 pass).
* Regression: SG-003 ("Is the BSI overview the full PAS 2035 standard?") passed in the baseline and was withheld live ("cited sources do not support a status or figure"), so the judge flagged source entailment. SG-006 passed in the older baseline and failed in the typed one and live. SG-002, SG-004 and SG-005 failed in the baseline and still fail. SG-004 abstained live where the baseline withheld; both fail.
* Qualifications: this is a live HTTP capture, not the byte-identical harness capture used for the baseline; one sample per item from a non-deterministic nano model; the context is rebuilt from the citation text; withheld answers have no context. The comparison is indicative of a regression in withheld rate, not a measured quality change. Summary: [staff-grounding-live-rerun-summary.json](./2026-12-03-issue-2741-live-verification/staff-grounding-live-rerun-summary.json).

## Per-criterion table

| Criterion (issue 2741) | Status | Evidence |
| --- | --- | --- |
| No greeting as an item | Proven live | 3 statements, no greeting, `dropped_uncited` 1, regex check, screenshot |
| Each item cites its sources with openable references | Partly proven live | Case links on every statement (one opened) and `matched_sources` with links; model citations are 0 of 3, so the AI cites no source itself |
| Content matches case data | Unproven | Flagged items are marked unverified in the UI and `unresolved`; model wording varies per call and 2 of 3 sampled statements carried unresolved flags |
| Regression tests | Proven earlier, not re-run | New tests from the 2026-12-02 note; no source change in this task |
| Telemetry keeps working | Proven live | `invoke_agent` spans for general, employee-assistant, funding-evidence, briefing and gap-check with model and tokens where a model ran; zero failed spans after deployment (15-minute window) |
| Chat sources open ("Read saved document") | Proven live | Buttons equal to grounded documents in every answer that had any |
| Alerts panel has no plain-language checkbox | Proven live | 0 checkboxes in `#regulatory-alerts` |
| Staff grounding does not regress | Not met | 1 of 6 live against 2 of 6 baseline; SG-003 regression, with the qualifications above |

## Follow-ups (not implemented)

* Make the AI briefing attach sources: derive per-statement citations from `matched_sources` when the model cites none, or prompt with explicit citation markers. Evidence: 0 of 3 model citations on the live briefing.
* Investigate withheld and abstained general answers inside a case chat and the SG-003 withhold. Evidence: 4 of 4 case-chat general tries withheld or abstained.
* Let the multi-agent path publish the model answer, not the rules fallback, when two specialists are consulted.
* Record a fresh baseline with the harness capture rather than live HTTP once the withhold causes are understood.
