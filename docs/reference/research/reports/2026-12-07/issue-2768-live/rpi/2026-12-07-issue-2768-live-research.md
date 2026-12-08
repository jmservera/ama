# Research: issue 2768 (2026-12-07)

Disposition: executed. Planning Readiness: Ready.

Issue body has no tick boxes; criteria C1 to C6 follow docs/reference/research/issue-2768-live-2026-12-03.md. Prior unmerged rounds (branch test/code-live-20261207T211247Z, commit 357f43b2b1) hold an oversize-rescan guard and actionable-first page order; main does not.

Live read 2026-12-07 ~22:20 to 23:55 UTC, revision 0000370 (build 646b8c2dd0; commit 357f43b2b1 is not an ancestor, 9857e27307, 33814ac0c1, 65b9f4dcf8 are). 120 pages, first 6,000 rows (raw: .copilot-tracking/research/2026-12-07-issue-2768-census-raw.txt):

* state: 5,772 failed, 158 ready, 53 stale, 9 rejected, 8 quarantined; display_state release-denied on all 6,000; actionable 0.
* failed outcome: 4,749 financial-held, 525 none, 231 timeout, 201 returned, 35 provider-unavailable, 31 suspended-before-dispatch.
* failed reason: 5,208 malformed or failed evidence proposal, 511 "Source capture exceeds bounded input", 46 attempts exhausted, 7 sensor readings cannot go to a real AI model.
* first 50 rows all ready, none actionable. Page banner: shared durable allowance exhausted/expired.
* paging is slow (about 25 s per 50 rows at depth), queue holds more than 6,000 rows.

Causes: spend-hold stored as failed (fixed on main, in live build; rows are historic), oversize rescans (511 rows, unfixed on main), release denial OQ-017 (needs named human), allowance banner (pool row unreadable via API). Unreadable: returned/timeout reasons (container logs not available to the test user).
