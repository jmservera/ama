## Executive Summary

The model is not the main bottleneck. Recent demo requests took 78.62–88.04 seconds, with 4.63–7.37 seconds in model inference. The priority path repeats the same portfolio privacy scan for each candidate. A 443-case synthetic fixture reproduced the repetition and showed that reusing one scan preserved every withheld value.

## What You May Not Know

The response applies privacy screening again against current records. Reuse must end before the model call and start fresh for rendering afterward.

## Findings

* C1: `store.py:ai_priority` calls `withheld_scope_values` separately for up to 40 candidate cases without a memo. `projection.py:_out_of_scope_values` scans the portfolio. The synthetic check took 0.717 seconds with 40 scans and 0.031 seconds with one; all 40 results matched exactly.
* C2: `store.py:_rec_view` screens the entire saved scope and individual rendered rows. `projection.py:out_of_scope_memo` already provides phase-local reuse. This view runs in the publication path and when reading a stored suggestion.
* C3: Live App Insights recorded 50.12–55.13 seconds before the agent and 21.74–23.54 after. The requests do not isolate CPU screening from SQL synchronisation, lock time or publication. A model switch would address only a small fraction of end-to-end latency.

## Recommendation and Alternatives

Use the existing phase-local memo while preparing the candidates and separately while rendering the recommendation. Do not cache between phases or requests. Keep all per-case checks, the shortlist, the prompt, and model and release controls unchanged. If substantial time remains, measure SQL synchronisation and publication before making further changes.

## Scope and Questions

Explain the latency of the staff priority suggestion, measure the suspected work on synthetic cases, and identify a change that preserves privacy and recommendation behaviour. Demo deployment is requested; Git publication is excluded until owner review.

## Decisions and Feedback

D1: Proceed with the existing memo rather than a model switch, shortlist change, or long-lived cache. Agent-owned under the requested end-to-end task. Demo deployment remains subject to the repository gate and the user's later manual check.

## Risks and Open Questions

The fixture is less complex than live data; its speedup applies to the isolated screening step only. Guard against stale withheld values after model dispatch and verify actual timing on the deployed revision.

## Planning Readiness and Next Step

Research executed, ready for planning with C1–C3. No helpers. The next phase should specify a regression test for scan counts and fresh post-model data, and preserve the local full gate for deployment. No Git push.

## Research Record

Focused cycle on 2026-12-10, workspace tracking root. Starting evidence: three recent requests took 79–88 s and model calls took 5–7 s. Existing telemetry guidance governs cloud reads; the phase uses direct verification and no helpers. Examine application work, database/locking and model latency as competing explanations.

* Wider: correlated HTTP, agent, chat and database spans for three requests. App revision 387 was healthy when checked.
* Deeper: traced per-candidate projections, request memo behaviour, and publication rendering; benchmarked identical 40-person checks over 443 synthetic cases.
* Contrarian: request overhead is not fully covered by screening measurements; SQL lock entry synchronises and publication persists audit and recommendation state. Rejected any claim that the observed live wait is entirely explained by the synthetic benchmark. No second research cycle is needed to test this scoped remedy.
