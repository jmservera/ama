# Review: issue 2599 (executed once)

Outcome: conformant with stated limits. Boundary: diff of assistants.py, test_assistants.py and docs.

* Ledger, MAX_CHECKPOINT, RAI, privacy, scan and approval controls unchanged; first-failure delays unchanged.
* A person's request still revives a refused task; only proactive scans are limited.
* Residual: after 3 refusals a proactive task stays `disabled` until a person requests it (intended, ledger-bounded).
* Routed follow-up: deploy under the full gate, then verify proposals latency and rai-metrics after the 24 h window clears; decide on enabling ZF_AGENT_RESULT_ROUTE.
