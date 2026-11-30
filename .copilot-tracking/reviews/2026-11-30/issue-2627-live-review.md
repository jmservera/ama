# Review: issue 2627 (single pass, 2026-11-30)

Execution: self-review once, against the diff. Outcome: Conformant with qualifications.

* Read cache correctness: count check detects phantom rows from rolled-back writes (tested); a phantom plus an equal number of missed earlier-timestamp rows is theoretically undetected, needs a clock regression under the append-only serialized writer. Routed as follow-up.
* Index on an append-only ledger table: idempotent DDL; not exercised against SQL Server here. Routed to deploy verification.
* Hosted CI and live re-measurement not performed.
