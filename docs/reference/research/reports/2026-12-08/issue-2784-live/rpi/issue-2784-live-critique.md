---
title: Plan critique, issue 2784 live (2026-12-08)
---

Single final-candidate critique. Verdict: proceed with changes applied directly.

* Finding 1: do not "fix" the meter hold by editing the ledger or authority; owner rule forbids it. Applied: plan changes only the checker's reporting.
* Finding 2: do not turn the home-page FAIL into BLOCKED; a spend-held fallback is a real failure of the demo AI story. Applied: status stays FAIL, detail gains cause.
* Finding 3: parse the hold code only from the closed form `Hold reason: <code>` and the provider outcome from `consumption`; never echo free text. Applied.
* Finding 4: src is untouched, so tier is focused (scripts/demo is non-gate tooling). No conflict with confirmed decisions.
