# Critique of the plan (executed once, 2026-11-28)

Verdict: proceed with changes applied directly.

* Risk: default-on references `ag-cutover-test-ops` and would fail where it is absent. Mitigation: both templates are already scoped to resource group `ama` and environment `cae-cutover-test-demo` by `scopeOk`; keep an empty-name opt-out and keep the explicit id parameter taking precedence.
* Risk: existing test asserts the old opt-in condition. Update it to the new condition.
* Do not add Azure deployment; criterion 4 stays an owner action.
