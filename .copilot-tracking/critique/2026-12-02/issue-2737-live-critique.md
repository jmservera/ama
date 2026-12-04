# Issue 2737 critique (2026-12-02), executed once

Verdict: proceed with amendments applied directly.

* Risk: three sequential model calls triple latency (live asks already take 8-36 s). Amendment: cap sub-agents at 3, skip the repair for a sub-agent when the call budget is spent, and keep the per-call timeout unchanged.
* Risk: raising chat `max_calls` or `max_depth` only in the panel would still be held by the ledger. Amendment: raise the chat authority bounds together, in one constant source (`chat_demo_meter`).
* Risk: merged answer bypassing guards. Amendment: all existing checks (tool-like output, isolation, action claim, regulatory guard, unsupported claims) run on the merged text and on each raw reply; a sub-agent whose reply fails the typed contract is dropped with a visible note and an all-failed result is withheld exactly as before.
* Risk: telemetry regression. Amendment: one `invoke_workflow` span per sub-agent, annotated with model, tokens and skill through the existing `_annotate_exchange` on every span; the root span keeps its current attributes.
* Risk: seeding more demo authorities widens spend. Amendment: only under the owner demo override that already seeds `quality-evidence`; same 15 minute slot, 1000 call and 10M token ceiling, synthetic labels.
* Out of scope: SQL write-lock contention, deploying the fix to the live container (not requested; no Azure change).
