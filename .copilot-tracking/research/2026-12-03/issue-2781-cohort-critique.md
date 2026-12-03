# Critique: issue 2781 cohort plan (single pass)

Verdict: proceed with amendments.

* Amendment 1: do not widen `MAX_WINDOW`; leave the simulator control alone and record it as unprovable for 2028.
* Amendment 2: the API fix must keep fail-closed behaviour: only an explicit `declined` consent changes the no-readings state.
* Amendment 3: the live API image is not rebuilt in this task (deployment is a separate gated step); record the live check result before and after the SQL apply honestly.
* Amendment 4: 0355 is added by `merge-apply`, which leaves the other 20 controls unchanged; the cohort count in the check stays 20 because it filters by list.
Dispositions: all applied directly.
