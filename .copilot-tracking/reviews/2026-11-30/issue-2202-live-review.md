# Review: issue 2202 live proof (2026-11-30), executed once

Outcome: Conformant. Boundary: working-tree diff against HEAD 3ebbe65b27.

* Tag acceptance is anchored (`$`), 7 to 40 hex only; mutable and short tags fail; digest path unchanged. Tested.
* Evidence dir holds no credentials (scan clean); probes read secrets at runtime only.
* Per-criterion table states unproven items (rollback drill, job provenance, SQL counts) with reasons.
* Low: docstring line is long; transient SQL write-lock chat stall is a demo risk left as follow-up.
No open material findings. Human and hosted CI approvals remain required and unchecked.

Follow-ups: 1 reduce S0 write-lock contention effect on chat Send (value: demo reliability); 2 rollback drill if authorised.
