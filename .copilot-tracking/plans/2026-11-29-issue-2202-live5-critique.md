---
title: Issue 2202 live critique (2026-11-29 pass)
---

Critique executed once. Verdict: compatible. Findings applied: (1) fixing at `chat_add_message` covers question and answer saves and thread messages from other callers, rather than loosening the ledger immutability check, which must stay strict; (2) the retry must be bounded and lock-busy only; (3) do not claim the live 400 is fixed, since deployment is not performed. No conflict with confirmed owner decisions.
