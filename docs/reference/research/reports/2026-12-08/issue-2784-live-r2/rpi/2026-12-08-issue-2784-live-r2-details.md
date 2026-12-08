# Details
Phase 1: scripts/demo/check_demo_baseline.py run_gap_check; loop of 2 attempts, `time.sleep(10)` between, raise RuntimeError with last status. Phase 2: test with fake context returning 500 then 200 and sleep patched.
