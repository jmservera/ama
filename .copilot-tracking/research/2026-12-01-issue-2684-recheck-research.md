# Issue 2684 recheck research (2026-12-01)

Research disposition: executed. Planning Readiness: Ready.
Parent task: issue-2684-live-20261201 (PR #2685, content-free `withhold_reason`, own case id exempt).
Scope: synthetic demo, desktop only, resource group `ama`. No credential printed.

## Findings

1. The deployed fix never ran. Revision `--0000289` (created 19:29Z) had three containers: `api` still on image `57a1f985e`, plus a stray container `ca-cutover-test-demo-api` on `fbb4b1b43` (the #2685 build). The stray container crash-looped (same defect as revision 0000287: an image update without `--container-name`), and `/healthz` timed out at 60 s. Fixed by `az containerapp update --yaml` (template reduced to `api` + `otel-collector`, `api` -> `fbb4b1b43`): revision `--0000290`, Healthy, `/healthz` 0.10 s. At 20:36Z another actor created `--0000291` with the same stray third container (image `2119f0c16`), state `ActivationFailed`; not touched, recorded as an open item.
2. On the corrected build the id-bearing question still withholds, deterministically (4 of 4), with `withhold_reason` = `unsupported-number-and-status`. The id-less variant of the issue question answers.
3. Which claim: the in-container sample (same code, same 36 sources, prompt of 974 tokens equal to the live receipt, temperature 0.3, via `az containerapp exec` on revision 0000290 with the app's managed identity) produced replies such as "The funding route is confirmed as WH:SHF Wave 3, and the funding status is confirmed ... next step is obtaining the resident's decision", citing only `blockers.0.next_action` and `blockers.1.next_action`. The guard lists `3` (from "Wave 3") and `confirmed` as unsupported. Both are true of the record (`funding.route` = `WH:SHF Wave 3`, `funding.status` = `Confirmed`) but the model did not cite those two sources. So the guard is right about the citation and the model's citation is wrong; the same model also produced fully cited replies in other samples.
4. Why the rules fallback did not rescue it: `chat_case_answers.OTHER_CASE` is `\bZF-\d+\b`, which matches `ZF-2025` inside `ZF-2025-0029`. `answer()` treats it as a different case and returns the "can only use that case" fallback, so `ChatPanel._rules_answer` returns None and the withhold stands. Local reproduction: `answer("ZF-2025-0029", "What is the funding blocker for ZF-2025-0029 and what do we need to do?", facts)` returned kind `fallback` with no citations; intent is `funding`, which has a cited answer when the id is not in the question.

## Decision

Fix the grounding, not the guard: match the full case id in `OTHER_CASE` (`ZF-\d+(?:-\d+)*`). A different id (`ZF-2025-0030`, `ZF-2`) still routes to the other-case fallback. The unsupported-figure guard is unchanged.

## Evidence pointers

* [live probe script](../../docs/reference/research/issue-2684-live-2026-12-01/chat_probe.py)
* Live receipts and in-container samples are summarised in the research note under docs/reference/research/.
