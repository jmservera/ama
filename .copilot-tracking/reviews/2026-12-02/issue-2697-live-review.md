# Review: issue 2697 (single pass)

Execution: done once. Outcome: conformant for the local scope; one criterion unproven for the demo.

Assessed boundary: the diff of this branch against its base.

* Fix addresses the ranked causes: prompt, tolerant parsing, one repair retry, visible caveat.
* Safety checks preserved: unsupported figures and statuses still fall back to the rules answer (tested); isolation, action-claim and regulatory checks unchanged; no record writes or approvals added.
* Cost: the retry doubles worst-case model calls per question (cap 2, meter authority 2). It fires only when parsing fails or citations cannot be resolved.
* Routed follow-up 1: after the coordinator deploys, re-run `probe_live.py` for five or more questions and append the answers and sources to the research note.
* Routed follow-up 2: the full `src/core` discovery did not finish in the session; hosted CI or the coordinator gate should confirm it.
* Pre-existing and out of scope: `test_paired_report_command` failures and three `src/core` mypy errors.
* Process deviation: source edits preceded the plan and the implement-start witness (recorded as a witness qualification).
