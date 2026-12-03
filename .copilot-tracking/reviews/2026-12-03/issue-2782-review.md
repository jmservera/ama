# Review issue 2782 (single pass)

Execution: self-review of the diff. Outcome: conformant for the local scope.

* Pin is pure in seed and as-of; only ZF-2025-0031; other handoffs unchanged.
* `repair-baseline` deletes only marker-carrying Design and Consent records on one case; tested not to touch user documents.
* Routed later work: apply `repair-baseline` and the handoff times on live (coordinator); reconcile with spec 2781 when it lands; live roster mapping of Aadi Kapoor is unverified.
