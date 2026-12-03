---
title: Issue 2736 withhold-diag review
ms.date: 2026-12-03
---

Review executed once on the exact diff after implementation. Outcome: conformant with follow-ups.

* Content safety: the diagnostic holds integers and fixed names only; tests assert planted words and a figure are absent from the receipt and the redacted log line.
* Gates: `unsupported_claims`, isolation matching and frozen prompts are unchanged; the only `chat_isolation.py` edit swaps two redacted placeholders for `none`.
* Behaviour: the guard call now binds its decision with a walrus; the control flow is unchanged. Citations gain `reference` only for known provisions.
* Validation: 213 core, 102 api and agents `chat_eval` tests pass; ruff clean; mypy at its 3-error baseline.
* Open, routed to later work: live visibility of the new fields needs a deploy; the SG-005 `isolation-withheld` collision needs its own diagnosis.
