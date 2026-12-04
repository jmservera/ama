# Issue 2715 review (executed once, 2026-12-02)

Boundary: working-tree diff against HEAD ee75a54362.

Outcome: no significant findings; routed work is follow-ups only.

* Provider is validated against a closed literal set before any span or metric label; content cannot enter (test covers a canary).
* Metric labels for the invoke histogram rise to three (operation, agent name, provider); the existing cap of three still holds in `test_errors_metrics_and_usage_are_content_free_and_bounded`.
* The collector rewrite conditions are unchanged; the provider is set only where the rewrite applies.
* Evidence claims separate proven (offline, read-only live counts) from unproven (live portal, deployment).

Follow-ups (ranked): 1 deploy and re-query `invoke_agent` provider coverage; 2 decide whether held-before-model chat spans should leave error status (with 2708 and 2713); 3 verify token aggregation on `invoke_agent` in the portal.
