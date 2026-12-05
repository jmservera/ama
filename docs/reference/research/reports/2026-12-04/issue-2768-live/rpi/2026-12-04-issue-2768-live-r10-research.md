# Research r10, issue 2768
Date 2026-12-04, revision ca-cutover-test-demo-api--0000347 (image r4-ed099cad2), read-only, session via scripts/demo/demo_session.py (cookie in private temp dir, deleted).
Findings: paging 45 pages gave 2,250 rows: 2,128 failed, 58 ready, 55 stale, 6 rejected, 3 pending (at first read; none pending at second read). Failed outcomes: 1,829 financial-held, 168 none, 66 returned, 47 timeout, 9 suspended-before-dispatch, 9 provider-unavailable. Hourly failed rows were 2 to 4 per hour until 22:00 UTC, then 249 in the 22:00 hour (115 without outcome) and 8 in 23:00. 20 ready rows were created in the 22:00 hour. First 50 rows: 22 release-denied, 20 stale, 8 ready, 4 actionable.
Image ed099cad2 does not contain 9857e27307 (unsent finance hold stays pending), so the hold fix is not deployed; ancestry checked with git. The 22:00 burst coincides with other demo jobs; its cause is not attributable from this read.
C4: rule that rejects replies is not logged on main (6 more returned rows). Commit 4290dcf707 (other local branch) logs a closed reason.
Planning Readiness: Ready. Disposition: executed.
