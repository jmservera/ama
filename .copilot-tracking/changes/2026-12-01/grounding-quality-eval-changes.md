---
description: Real-model pilot capture, native evaluation and improvement evidence
ms.date: 2026-12-01
---

# RPI Changes: Grounding quality evaluation

## Metadata

* Task ID: `grounding-quality-eval`
* Related plan: [.copilot-tracking/plans/2026-12-01/grounding-quality-eval-plan.md](../../plans/2026-12-01/grounding-quality-eval-plan.md)
* Implementation date: 2026-12-01

## Scope and Status

Full plan in scope; P05 and P06 are complete. The owner authorized six serving-model
calls and one of three additional Foundry runs. All six serving calls have
now completed, without retries; the judge run completed as well.
The unchanged v2 rubric evaluated SG-001 to SG-006; all are easy.
Employee advisory lenses are not specialist-worker proposals.

## Planned Validation

Offline capture, input/privacy bounds, actual native results, existing
registry/runner/public-provenance tests and relative-link/whitespace checks.
No full local gate. Hosted Source projects CI succeeded at published
`f615fe559`; later local evidence changes are not covered by that old head.

Validation classification: focused tier. This child changes only evaluation
evidence, registry entries and explanations; it changes no runtime, dependency,
permission, gate semantics or security control.

## Completed Work

P05-T01 capture is complete: every response returned
`gpt-4.1-nano-2025-04-14`. The application published four answers, one
abstention and one withheld reply. Exact model inputs, raw answers, published
payloads, usage and source bundles are retained locally before judging.
Native preparation passed all six actual candidates. These are not six
successful task answers; application abstention/withholding remains visible.

### P05-T01: Genuine capture and native judging completed

The unchanged v2 evaluator completed run
`evalrun_5e21d410fbef47b7b3e7c2f46ddbaa50`: one passed, five failed, zero
item errors. The
[src/agents/evals/staff_grounding_model_pilot_v1.json](../../../src/agents/evals/staff_grounding_model_pilot_v1.json)
reporting projection preserves raw model text, published outcomes, metadata
and exact native judge reasons; full evaluated payloads remain in Foundry.
No expected answer entered a serving prompt. Six serving calls and one of
three additional judge runs are spent. Two judge runs remain unused; no
serving calls remain authorized.

### P06-T01: Failure analysis and focused validation completed

The [src/agents/evals/staff-grounding-guide.md](../../../src/agents/evals/staff-grounding-guide.md)
records all six outcomes and seven dimension totals. It separates the old
scripted-control 50 percent from the genuine 1/6 acceptance result, identifies
application citation-prefix and negated-completeness failures, missing case
evidence/handoff, weak reference selection and the judge's valid bundle-status
citation mismatch. No score was corrected manually or threshold weakened.
Runtime improvements remain proposals.

The result asset is registered in the agents evaluation registry and public
provenance register, with the data dictionary, agent synthesis, index and
append-only knowledge-base log updated. Nineteen focused registry, runner and
public-provenance tests passed; the unchanged 30-case JSON/CSV validator
passed. Changed JSON and relative links passed; `git diff --check` passed.
An initial root invocation used subdirectory-relative `PYTHONPATH` entries
and failed three test-module imports; the corrected root recipe passed all
19 actual tests. No dependency was installed and no full local gate restarted.
A broader whole-file link scan found 17 broken links in historical log
entries, also present at `HEAD`. Those append-only entries were not changed.
The scoped check passed links in all added Markdown, six changed JSON files
parsed, and recorded model identities, item counts and the 9,132-token total
were verified. A final focused rerun passed the same 19 tests.

## Implementation Annotation: Conservative Upload Quarantine

Offline capture rejected SG-002 before any paid call because the existing
pattern scanner interprets escaped public `\n26th` as a postcode (`n26th`).
The pilot now excludes the affected public provision before inference and
records a gap and source ID. It does not weaken any scan or rewrite the
immutable text. This is an evaluation-only restriction and limits direct
production comparability. Fourth offline capture passed all six prompt paths
and native preparation, with zero paid calls. Earlier local failures remain
in session evidence; no candidate retry has occurred.

## Business Alignment

* None.

## Blockers and Remaining Work

No remaining implementation item in this child's plan. New evidence is
validated but not independently reviewed. Parent publication and review
requirements remain separate, as do the proposed runtime corrections and
reference reader. No automatic extra run is authorized by this plan. Remote
publication remains subject to the existing independent-review requirement;
no passing review is claimed for this evidence.
