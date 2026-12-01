# Critique: issue 2684 plan (2026-12-01)

Execution: one critique of the final candidate. Verdict: proceed with findings applied.

* Finding 1: exempting any token that looks like an id would weaken the guard. Applied: exempt only the tokens of the thread's own case id, so a wrong id (for example `ZF-2025-0030`) is still withheld. A regression test covers both.
* Finding 2: the reason code must not carry content. Applied: fixed vocabulary of codes, number and status classes only, no token values, stored in the turn receipt.
* Finding 3: the live revision change is a production-adjacent action. Applied: backup of the template kept off-repo, change limited to removing the stray container and setting the intended image, no secrets printed, rollback is revision `--0000287` (known broken, so rollback is not advised).
* Finding 4: do not claim the code fix is live. Applied: the changes record marks criterion 2 as partly proven (differential live evidence plus unit test, deployment not done).
