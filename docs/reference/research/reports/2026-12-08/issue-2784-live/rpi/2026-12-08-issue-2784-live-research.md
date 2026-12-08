# Research 2026-12-08 issue 2784
Disposition: executed. Planning Readiness: Ready.
Evidence: live checker runs against ca-cutover-test-demo-api rev e646b8c2dd0 (image 646b8c2dd0). Run 1: 51 PASS 1 FAIL 6 BLOCKED 2 NOT RUN, exit 1. Run 2 (--skip-deployment): 24 PASS 1 FAIL 4 BLOCKED 3 NOT RUN.
Finding: staff API under heavy load (http-slow GET /api/me 30-96 s in container log; 120 s client timeouts). /api/me HTTP 500 and the map FAIL "after 0 clicks: TimeoutError" are unreadable states, yet the map one is reported FAIL, contradicting the checker's own definition (FAIL = value read and differs). Defect in scripts/demo (not src).
Outputs: docs/reference/research/2026-12-08-issue-2784-run1-output.txt, run2.
