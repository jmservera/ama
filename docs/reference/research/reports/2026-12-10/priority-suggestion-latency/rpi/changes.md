# Priority suggestion latency changes

## P01-T01: Reuse visibility screening within each phase

[Store](../../../../../../../src/core/src/zava_forward/core/store.py) now passes one portfolio screening snapshot through preparation and a fresh snapshot through recommendation rendering. Candidate selection, model input, case-level visibility checks, citations and review behavior are unchanged.

[Regression tests](../../../../../../../src/core/tests/test_priority_validation_failure.py) verify one scan before the model phase and one afterward. The priority, data-protection and ranking suites passed 68 tests. Ruff and `git diff --check` passed. Core mypy reported the same unused ignore at `synthetic/device_provision.py:127` on `origin/main` and the candidate.

The local priority handler processed a 443-case synthetic fixture in 0.097 s with reuse versus 1.020 s without, with identical returned items, policy order, source and overlap. Portfolio scans fell from 48 (including the two explicit initial snapshots in the unshared harness) to 2. The benchmark used rules-only mode and did not exercise live SQL or model latency.

## P01-T01 addendum: Expose priority stages around the model

App Insights confirms the screenshot's 87.18 s request has no child span before the 55.13 s agent start offset. The HTTP root covers that interval, but preparation, privacy screening, the start audit and the continuity read had no stage instrumentation. SQL statements can contribute attributes to the root without creating individual spans.

The priority request now emits fixed-name preparation, visibility, preflight, publication and response-view stages. The test asserts their parentage and ordering around the agent and that the stage attributes contain only `zf.stage`. The five focused suites passed 99 tests. Ruff and whitespace checks passed.

## P02-T01: Approved demo rollout and live timing

The owner explicitly approved the demo-only exception for this priority latency and tracing candidate on `ama/ca-cutover-test-demo-api`. Demo-only owner override; full local gate not run. The source is the four-file local candidate based on `84c4dc83601b27882c171edae82ecabb842baefe`; unrelated working-tree policy edits are excluded. Last known-good revision: `ca-cutover-test-demo-api--0000387`, API image `sha256:3ae8bc50fd15a6518a5bb60da27d4ad92b7feeec0483bd2917d517a5875e967b`.

The owner approved the historical single-IP publishing window. The reviewed image was uploaded as `sha256:2444af0746772bf8784e620da663a3d61f9829a39b054878b6dc3ad388421dac`. Registry controls were restored and read back: public Disabled, default Deny, exports disabled, zero IP rules. The owner retains manual approval before any Git push. Applicable hosted CI and ordinary publication requirements remain unperformed.

Independent scoped review: Pass, no significant issues. It confirmed that publication recomputes privacy screening under the store lock, and that ranking, fallback logic and trace content boundaries are unchanged. Residual coverage: the regression verifies phase ordering, but does not inject a newly withheld value mid-call or exercise live SQL persistence.

The reviewed files were committed locally as `a98fb372fe440919948b35d4851c3bf1004e6532`; the image was built from the exact committed `src` subtree. The initial attempt to publish with exports disabled failed and was restored. The subsequent approved exports/public/single-IP window succeeded. The first healthy deployment was rolled back because the smoke expected public `/livez` to return 200. The original image also returns 401 there through EasyAuth; this was a harness error, not an unhealthy app.

The same candidate is now Healthy/Running with 100 percent traffic on `ca-cutover-test-demo-api--priority-a98fb372f-v2`. Normalized template hashes match before and after, excluding only the API image and revision suffix. Unauthenticated `/healthz` returns 200; `/livez` and `/api/me` return 401. Both authenticated checks return 200.

The five focused suites passed 99 tests locally and the same 99 tests passed inside the actual Python 3.12 image. Ruff, formatting and whitespace checks passed. Core mypy retains the identical baseline unused-ignore error. Full local gate and hosted CI were not run for this unpublished demo exception.

Live sign-in initially stalled because the harness submitted before the actual Microsoft Sign in form was ready. Waiting for that button fixed sign-in. An APIRequestContext POST then returned 403 at the auth boundary; a normal same-origin browser fetch passed without weakening controls.

Three fresh live suggestions took 42.002 s (validated AI, direct ACA URL), 35.025 s (rules fallback after `withheld_value` validation, public URL), and 29.452 s (validated AI, public URL). The latter displayed the same ordered five cited cases in the employee UI and retained the human Accept control. No proposal was accepted, edited or rejected. The last pending suggestion is a validated AI result. These are individual samples, not a population performance claim.

All five new priority stage names were observed in the first exact live trace. Preparation took 7.31 s, preflight 1.77 s, agent invocation 16.41 s (chat 7.78 s) and publication 16.34 s (view 13.20 s). Nested spans overlap. Remaining latency includes privacy-view work and SQL lock waits; this change does not claim to remove either. Baseline requests took 78.62, 88.04 and 87.18 s.

## Plan update and business alignment

The owner's explicit demo-only exception replaced the full-local-gate dependency in P02-T01 for this named synthetic target. No production or standing bypass was introduced. The original adverse critique remains retained. No BRD, PRD or ADR requirements are cited by this bounded plan; Business Alignment: none.

## Remaining work

Owner manual functional and timing review precedes any Git push. Hosted CI has not run. Additional SQL or privacy-view optimization is outside this candidate and needs a separately scoped follow-up.
