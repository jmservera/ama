# Critique issue 2782 (single pass, final candidate)

Verdict: proceed with amendments, applied directly.

* Risk: changing `enrich` alters other tests that count handoffs. Mitigation: pin leaves counts unchanged (state stays Offered).
* Risk: `repair-baseline` could delete user documents. Mitigation: remove only records carrying the `demo_document_seed` marker with kind Design or Consent on ZF-2025-0031.
* Risk: gap percentage test (30 percent). Pinned case still counts as a gap case.
* Assumption flagged: spec 2781 absent; baseline inferred from issue and runbook.
