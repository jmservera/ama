---
title: Issue 2782 live critique
ms.date: 2026-12-03
---

Executed once on the final candidate plan. Verdict: proceed with amendments, applied directly.

* Risk: `demo_consent_mix apply` would wipe 274 non-allowlisted controls. Amendment: add a merge mode; never call the replace mode on live.
* Risk: changing consent without an audit row. Amendment: use `set_home_consent` (audited, actor `demo baseline reset`) for homes with a control; new declined controls carry no previous state.
* Risk: partial live write. Amendment: inspect, apply, re-inspect in separate jobs; the merge is one transaction.
* Risk: checker edits that hide drift. Amendment: keep the check strict for the 20 spec homes and for `ready` proposals; leave other rows unchanged.
* Prune: no safe route; do not drop ledger triggers. Recorded as unproven.
* Tier: src/core changes make this a FULL-tier change; the coordinator runs gates, this task runs targeted tests only.
