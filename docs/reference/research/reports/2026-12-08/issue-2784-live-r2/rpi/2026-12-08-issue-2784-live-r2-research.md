# Research 2026-12-08 issue 2784 (live r2)
Research disposition: executed. Opening: prior notes 2026-12-04 and 2026-12-08 (00:19 UTC run) exist; re-run live checker at HEAD d232683927, classify each criterion. Findings appended below.

## Findings (live run 03:20 UTC, build d232683927, rg ama)
* Run: `make demo-check ARGS="--with-model-call --json"`, 6 min, exit 1. 60 PASS, 7 BLOCKED, 1 FAIL. Raw: docs/reference/research/2026-12-08-issue-2784-live-r2/run1.txt.
* AI hold from the 00:19 run has cleared: meter 999987 calls left, hold none; home-page answers 3 of 3 PASS, case-page runs 2 and 3 PASS. Run 1 case page FAIL: 28 s over the 20 s budget (cold, shared load; map took 21.5 s in the same window).
* ZF-2025-0031 gap check BLOCKED: HTTP 500. Server log: `cause=sql-write-lock-busy` on POST gap-check (17 s). server.py maps the lock timeout to 503 only for GET/HEAD and chat thread creation; other POSTs keep 500 by design (issues 2237, 2245). Gap check is documented read-only, so a single retry in the checker is safe; src left unchanged (no full tier).
* Still BLOCKED, not guessable from here: consent expiry (private SQL), release expiry (no dated version in any GET), AI summary permission on 0029 (resident app only), build commit az exit 3, load job no executions, consent counts no reader.
* Issue body holds no checkbox list; criteria are the sentences of its spec (see changes table).
Planning Readiness: Ready.
