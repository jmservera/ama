# Review: issue 2828 live (2026-12-04)

Execution: executed once, direct diff read plus targeted tests. Outcome: conformant for the local change; live proof outstanding.

Findings routed to later work (not repeated in this task):

1. Deploy and rerun `check_demo_baseline.py --with-model-call` to prove the law answer 3x3 and the gap-check wording (owner-approved deployment).
2. Owner-approved `demo_document_seed repair-baseline` for the stray files.
3. Residual risk: a replaced draft has origin decision_rule, which the baseline check rejects for home page runs where the model repeatedly omits a timescale.
