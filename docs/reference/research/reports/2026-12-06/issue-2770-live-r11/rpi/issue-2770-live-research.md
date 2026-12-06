# Research issue-2770-live (round 11)
Disposition: executed. Planning Readiness: Ready.
Issue has no tick boxes; criteria C1-C5 (alerts visible, synthetic labelled, AI help demonstrable, plain panel, existing behaviour intact).
Live revision 0000357 (r14-98f478d86): alerts API 200, panel shows 1 alert with synthetic-demo label, 0 checkboxes; RegulatoryChat 403; staff assistant ignores alerts (workflow-only reply). Root cause: alerts never enter chat context/facts. Fix exists on sibling branch (cda386a00a); main lacks it.
