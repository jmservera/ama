<!-- markdownlint-disable-file -->
# Task Research: Priority fallback reliability

| Field | Value |
| --- | --- |
| Date | 2026-12-10, current user request |
| Researcher | RPI parent, direct investigation |
| Output mode | convergence |

## Executive Summary

Research complete. Three of six recent recorded runs failed output validation;
the latest inspected recommendation records `withheld_value` with no dropped
citations. A constructed regression proves that an unrelated contact note can
collide with fixed metadata in a valid citation. Correct that bounded defect
and preserve diagnostics separating explanation from citation failures.
The exact historical private phrase is unavailable and is not inferred.

## What You May Not Know

The current failure record retains a category, not the matched private
phrase. Rejected output can be withheld entirely; do not expose it to debug.

## Findings

### C4: The observed failures are validation, not model availability

The six recent priority invocations split equally between completed and
output-failed-validation. The latest inspected record, created at 13:20:33,
records `withheld_value`, no dropped citations, and a rules result. Source:
live AppDependencies and read-only authenticated latest recommendation.
Evidence-backed finding; this small sample does not establish a general rate.

### C5: Fixed citation metadata can be mistaken for another case's private text

In the constructed fixture, the same resolving `Resident decision` citation
passes without an unrelated contact note and fails with `withheld_value` when
that note contains the field name. Store.ai_priority checks the entire label
against per-case withheld strings. Store._rec_view repeats the entire-label
check, so a correction must cover validation and publication.
Evidence-backed finding; sources: src/core/src/zava_forward/core/store.py,
ai_tasks.py:resolve/source_labels and projection.py:withheld_scope_values.

### C6: Resolution is not authority to disclose the citation's value

The source-label builder has fixed field metadata, but also dynamic Contact
labels and actual case values. Only an exact current source-label match with
a recognized static field name may omit metadata from content screening.
The value, free-text reason, unknown label and dynamic prefix must retain
the current privacy check. This rules out skipping all resolved citations or
globally allowing phrases. Evidence-backed design constraint from the source
builder, projection regressions and the contradictory alternatives.

## Recommendation and Alternatives

Select a narrowly scoped metadata/value distinction for currently resolving
priority citations, applied in both validation and rendering. Leave global
withheld-value extraction, raw-output screening, ranking and prompts unchanged.
Record only `reason` or `citation` as an additional failure part, never the
matched value. Reject global phrase exceptions and skipping citation checks;
defer retries because they add model cost and latency without resolving the
demonstrated contradiction.

## Scope and Questions

* Goal: explain intermittent fallback and identify a correction with regression evidence.
* In scope: priority validation, source labels, privacy projection and associated tests.
* Excluded: ranking changes, accepting proposals, retries, model switches, deployments and Git push.
* Q1: Which validation branch fails in recent live runs?
* Q2: Can trusted citation metadata be distinguished from actual data without allowing leaks?
* Q3: Which negative cases disprove an unsafe shortcut?

## Decisions and Feedback

D2: Automatic investigation and implementation authorized by the current
owner request. Continue C4 onward from the parent research's C1-C3. No new
plan critique or session Review, following child defaults. No subagents.
D3: Limit correction to citation metadata and content-free failure detail.
The root is privacy-sensitive: targeted local checks do not authorize a new
deployment, general publication or a full-gate success claim.

## Risks and Open Questions

No historical phrase match can be asserted without recorded evidence.
Resolved citations can still contain prohibited values; resolution alone
must never bypass privacy checks.

## Planning Readiness and Next Step

Research disposition: executed. Planning Readiness: Ready for the bounded
local correction, C4-C6. Participation: agent-owned under the automatic parent.
The historical phrase remains unavailable, not a blocker to fixing the proven
defect. No human decision is needed for the local scope. New deployment and
publication remain outside the approved local continuation.

## Research Record

* Root: .copilot-tracking/research; date source: current request.
* Primary path: .copilot-tracking/research/2026-12-10/priority-fallback-reliability-research.md.
* Posture: focused, selected for bounded internal failure evidence.
* Extensions selected: repository source/testing rules and ama-telemetry-triage.
* Web, experimental/statistical and external research skills skipped: no relevant external question.
* Prior knowledge: parent latency research and the prior direct citation-collision reproduction.
* Candidate areas: Store.ai_priority, ai_tasks source labels and projection withheld-value matching.
* Current boundaries: read-only research; only this artifact and mandatory RPI tracking may change.
* Wider: checked live revision and model outcomes, then mapped priority JSON, citation resolution, projection and persistence.
* Deeper: traced the exact withheld_value branch and reproduced a resolving citation failing solely because of an unrelated note.
* Contrarian: raw resolved values can still be prohibited, dynamic label prefixes can contain input, historical citations can stop resolving, and free reasons have no citation authority. Preserve all those checks.
* Synthesis: select C5's bounded correction under C6's negative constraints. No second cycle is needed for this scoped change; no claim that every historical fallback has the same cause.
* Self-check: all questions answered within the stated historical-data limit; no external sources or helpers; no secrets or rejected text retained; no source files edited during Research.
