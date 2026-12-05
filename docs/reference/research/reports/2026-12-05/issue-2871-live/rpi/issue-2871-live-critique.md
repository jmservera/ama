# Critique (single pass, final candidate plan)

Verdict: proceed with amendments applied directly.

* Risk: global ratio must not hit AI roots by accident. Disposition: AI roots (`chat`, `invoke_workflow`) are unflagged and use the global ratio, default 1; routine ratio never applies to them. Kept.
* Risk: GET AI endpoints dropped. Disposition: AI path prefix list excludes them from routine. Applied.
* Risk: remote parent decisions overridden. Disposition: ParentBased preserves remote/local parent flags. Applied.
* Risk: SDK silencing hides failures. Disposition: level WARNING keeps warnings and errors. Applied.
* No finding conflicts with owner decisions; no user decision required.
