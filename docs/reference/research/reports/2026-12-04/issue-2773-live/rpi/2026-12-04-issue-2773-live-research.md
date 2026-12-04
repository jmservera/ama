# Research 2026-12-04: issue 2773 live pass r4

Research disposition: executed (reuses the three 2026-12-03 notes under docs/reference/research/2026-12-03-issue-2773-*, adds new live evidence).
Planning Readiness: Ready.

## Findings
* The issue body has no tickable list; criteria follow the goal text (see the prior per-criterion tables).
* The #2790 provenance-label fix is on main (`_is_provenance_label` in projection.py) and deployed (revision 0000344, image r2-9acdd2cb1). Log Analytics 30h by revision (withholds-by-revision.tsv): zero `gap.source` or contacts-purpose other-case withholds after revision 0000328.
* Still logged on 0000335 to 0000343: other-case 10-char `finance.invoices.n.status` (about 1 to 9 per revision) and 9-char `service_requests.n.route` (revisions 0000339, 0000342). 0000344 has none yet (5 min of traffic).
* Own-case 16-char `resident.adjustment` withholds are a different gate (resident path, own-case) and are not regressions of this issue.
* Invoice status vocabulary in finance.py is Received, Matched and "Exception, with Finance"; none is 10 characters, so the matched value cannot be derived from code; identifying it needs other cases' data, which is out of bounds. A blanket exemption would loosen a security control without evidence, so no src change.
* Live capture on 0000344 uses a scripted Entra sign-in (credentials read at runtime, never printed).
