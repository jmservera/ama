# Issue 2684 recheck critique (2026-12-01)

Execution: executed once on the final candidate. Verdict: proceed.

* Does widening `OTHER_CASE` weaken isolation? No. It only decides whether the rules reply redirects; case access stays with `ChatIsolation`. A different full id still redirects. No change needed.
* Is the guard weakened? No change to `unsupported_claims` or the status regex. The wrongly cited generative text is still withheld; only the deterministic cited rules reply is shown instead, labelled as rules output.
* Edge: ids with extra segments (`ZF-2025-0029-1`) count as another case. Accepted; added to the test.
* Live proof needs an image build and deploy, out of scope. The funding-question criterion stays unproven live. Recorded.
