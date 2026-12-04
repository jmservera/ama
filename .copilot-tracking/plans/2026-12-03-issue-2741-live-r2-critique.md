---
title: Issue 2741 live round 2 critique
description: Single critique of the plan to split multi-id briefing markers
ms.date: 2026-12-03
---

Critique executed once. Verdict: proceed.

* Risk: splitting could turn an arbitrary bad marker into a ref. Applied: only parts that equal a known case id become refs; other parts stay unresolved as before.
* Risk: top-level `unresolved` and review record. Applied: unchanged; frozen prompt untouched.
* Risk: a statement previously flagged becomes record-matched and is never a verified item. Accepted: top-level `verified` is unchanged, so the label stays "Unverified".
* Gap: item-level split only; top-level list stays joined (recorded as a follow-up).
