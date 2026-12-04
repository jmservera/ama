---
title: Issue 2772 proof critique
date: 2026-12-03
---

Executed once on the final candidate plan.

* Verdict: proceed.
* Finding: confirm the deployed image contains the split before claiming live proof. Applied: image tag `b7403a68d` checked against `main`.
* Finding: no credentials or tokens in artifacts. Applied: credentials read at runtime; screenshots show only the synthetic display name.
* Finding: do not claim AC3 for every case from one sample. Applied: recorded as a sample.
* Rejected advice: redeploy to prove behaviour. It conflicts with the owner decision of no production changes and is unnecessary.
