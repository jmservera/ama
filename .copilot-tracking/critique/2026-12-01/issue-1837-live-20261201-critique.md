# Issue 1837 critique, 2026-12-01

Executed once on the final candidate plan. Verdict: proceed.

* Risk: a naive cross-case test passes the wrong way, because the fixture ranking includes ZF-2 and the challenge succeeds. Disposition: applied; the test removes ZF-2 from the proposal scope first.
* Risk: comparing ZF-1 detail before and after the scope edit differs. Disposition: applied; baseline captured after the scope edit.
* Test-only change, so no source tier trigger; FULL gate not run (owner rule; no src change).
