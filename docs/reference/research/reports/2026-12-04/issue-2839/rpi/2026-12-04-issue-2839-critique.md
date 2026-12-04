# Issue 2839 plan critique (single pass, final candidate)

Date: 2026-12-04. Verdict: proceed with amendments, all compatible; no user decision needed.

* Risk: caching the all-case screening across the model call would blind the post-model scope recheck. Disposition: applied; the memo is cleared when the model call returns, so the recheck recomputes from current data.
* Risk: a process-wide cache could leak between users or stores. Disposition: applied; the memo is a context variable bound to one `ChatPanel.ask`, keyed by store identity and user email and role.
* Risk: batching provision reads must keep the same exclusion rules and bundle content. Disposition: applied; the loop keeps its per-provision checks and only the fetch is batched; a test compares bundles before and after.
* Risk: a baseline latency budget could be mistaken for proof. Disposition: applied; the budget is a stated demo wait ceiling, and the changes record marks the live after-measurement unproven because no deploy is permitted.
* Rejected: removing the second grounding (weakens the TOCTOU recheck) and merging ledger `price`/`authorize` transactions (financial ledger, FULL tier risk, small gain).
