# Details

Phase 1: add `param failureAlertActionGroupName string = 'ag-cutover-test-ops'`; `var alertActionGroupId = !empty(failureAlertActionGroupId) ? failureAlertActionGroupId : (empty(failureAlertActionGroupName) ? '' : resourceId('Microsoft.Insights/actionGroups', failureAlertActionGroupName))`; condition `!empty(alertActionGroupId)`; use it in actions.
Phase 2: test asserts new condition and default name; runbook says default-on.
Phase 3: unittest in infra/tests, ruff, az bicep build both files.
