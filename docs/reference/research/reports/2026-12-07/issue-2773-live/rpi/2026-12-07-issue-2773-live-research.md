# Research 2026-12-07: issue 2773 live pass r6

Disposition: executed (prior passes r1 to r4 exist on main; this pass builds on them).

* Issue 2773 has no tickable list; criteria follow the goal text (see r4 note table).
* Open at start: live removal of the 10-char invoice status and 9-char route withholds (r4: fix local), the further 9-char document source and 6-char commitment status withholds seen since, and a fresh eval count.
* Log Analytics query by revision (8 days) shows: invoice status withhold last on 0000347 (image r4, pre-fix), none on 0000348 (r7-db8b99634, contains 185285d3a7) to 0000370; document source 9-char none from 0000352 (fix a0984db574); commitment status 6-char on 0000357 to 0000364 (not fixed in main).
* Planning Readiness: Ready.
