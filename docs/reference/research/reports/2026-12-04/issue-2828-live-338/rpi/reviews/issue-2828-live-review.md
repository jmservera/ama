# Review: issue 2828 live baseline fix (2026-12-04)

Execution: executed once, self-review of the final diff after implementation. Outcome: conformant for the local scope; live acceptance remains open until a deployment.

* Diff reviewed: three source and test files, docs note, index, log. No change to `unsupported_claims`, `STATUS_CLAIM`, thresholds, meter or `law_answer`.
* The request is added only for law questions with a bundle that states a required timescale; it is dropped with the bundle when the input budget is exceeded.
* Open work, routed to a later task: deploy and rerun `check_demo_baseline.py --with-model-call` (live proof); owner decision on alert-row threshold or window limits; latency and duplicate Resident decision line not examined.
* Risk: the small model can still omit 24 hours or use a status word on some live calls; the stored-provision replacement then applies, which fails only the generative-origin wording of the baseline check.
