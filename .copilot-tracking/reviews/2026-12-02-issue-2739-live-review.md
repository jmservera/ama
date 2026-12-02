# Issue 2739 review

Review executed once after implementation. Boundary: the local commit on `test/general-trace-live-20261202T223549Z`.

Outcome: conformant for the code and local proof; live post-fix verification is routed to follow-up work, not open in this task.

## Checks

* Root cause is evidenced from live App Insights and a controlled probe (note F1 to F5), not inferred.
* The fix is two small changes in `telemetry.py`; the raised limit (64) leaves ample headroom over the observed crowded chat span.
* Regression tests use the production limit, so they fail without the fix.
* Validation matches baseline: no new failures in `src/core` or `src/agents`, ruff clean, mypy unchanged.
* Disclosed: `implement-start` witness qualification (edits predated it); no live deploy of an unmerged branch.

## Routed findings

1. After merge and deploy, re-run the KQL in the note for `invoke_agent general` and `invoke_agent gap-check`.
2. Confirm PR #2734 agent registration is deployed and check the Foundry portal view.
3. Investigate `rejected` chat spans from background tasks held before the model.
