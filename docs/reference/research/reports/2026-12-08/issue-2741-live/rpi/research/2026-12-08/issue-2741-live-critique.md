# Critique: plan for issue 2741 live citations (2026-12-08)

Executed once on the final candidate plan. Verdict: proceed with changes applied directly.

* Risk: splitting on `;` could mark an invented label as resolved. Mitigation: every part must resolve as a real
  label of the same case; otherwise the whole marker stays unresolved.
* Risk: labels containing `;`. Mitigation: try the whole marker first.
* Risk: prompt hash change invalidates pinned tests. Accepted; update tests that pin it.
* Not changing `finish`, meter publication or the UI; `ai_consumption` shape untouched.
* Deploy to the live app is out of scope (no production change); post-fix live proof is recorded as unproven.
