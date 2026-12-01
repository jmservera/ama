# Research: issue 2684 (2026-12-01)

Disposition: executed. Planning Readiness: Ready. Full evidence: `docs/reference/research/issue-2684-live-2026-12-01.md`.

Findings (live, synthetic demo, `ca-cutover-test-demo-api`, employee host):

1. Withhold cause. `unsupported_claims` in `src/core/src/zava_forward/core/chat_panel.py` tokenises numbers. A model answer that restates the case id (`ZF-2025-0029`) yields tokens `2025` and `0029`. No cited source value contains them (cited values are `Confirmed`, `WH:SHF Wave 3`), so the answer is withheld as unsupported. The citation is right; the guard treats the case id label as a figure. Live differential: the same question without the id is answered (grounded); with the id it is withheld in 4 of 4 tries.
2. No reason code exists, so a withhold cannot be diagnosed from the receipt. Add a content-free `withhold_reason` code.
3. /healthz cause. Revision `--0000287` (created 17:24Z) carried a stray third container `ca-cutover-test-demo-api` (image `57a1f985e`, no env, no probes) next to `api` (`bf9d28f07`) and `otel-collector`. It crash-looped (exit 1, restart count 7, replica NotRunning), so ingress flapped: healthz 0.1 s, 12.8 s or a 15-90 s timeout. A deploy using `az containerapp update --image` without `--container-name` on a multi-container app creates such a container. Secondary: min replicas 0 gives a cold start.
4. Fix applied live (authorised, demo app only): revision `--0000288` with the stray container removed and `api` set to `57a1f985e`. Healthz then about 0.1 s repeatedly.
5. First chat reply on a warm app took 4.6 to 12.5 s: Azure OpenAI call time (one call, about 1000 tokens), not the app. The 5 s target is not met for chat; cause documented.

Gap: the code fix and reason code are not deployed (image build and registry window are out of scope for this run).
