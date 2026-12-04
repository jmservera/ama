# Research: issue 2828, Awaab's Law answer (4 Dec 2026)

Task: issue-2828-live. Research disposition: executed. Planning Readiness: Ready.
Scope (issue sections only): P0 Awaab's Law answer; P1 chat latency; P1 conversation id on each chat answer; meter-held rules fallback for law questions; duplicate "Resident decision" line.

## Evidence

* Live reproduction, 4 Dec 2026 about 11:50 UTC, employee host `ca-cutover-test-demo-api`, user Aadi Kapoor (Retrofit Programme Manager), skill `quality-evidence`, the exact runbook question, sign-in read at runtime from the owner's test files.
  * Case ZF-2025-0031 (thread CT-ff9799051018452c): 1 model call, 3,338 tokens, 88 s, `answer_origin=decision_rule`, text "No missing item is recorded on this case card." Citations shown: `ZF-2025-0031/owner` plus reference passages `awaabs-law-phase-1-guidance-2025@v1#0061`, `awaabs-law-regulations-2025@v2#0018` and `safety-and-quality-standard-2024@v1#0005`.
  * Home page (thread CT-a91bdac3ae14459b): 1 model call, 2,877 tokens, 37.8 s, `generative_model`, text "The provided sources do not specify detailed requirements for damp and mould under Awaab's Law"; citations `#0006`, `#0006`, `#0005`.
* Local replay with the law store seeded from `docs/reference/regulatory` (local ids end `@v1`; the live store holds `@v2` of the regulations, so offsets below are indicative for v2).

## Findings

1. Why `#0006` ranks first for the plain question: `LawStore._search` ranks by summed term hits, and "awaab", "law", "require" and "damp" hit the section "1.4 Awaab's Law requirements on social landlords". `#0061` and `#0018` rank first only for the empty query, which is the topic query ("quality safety damp mould retrofit") used by `_ground_rules` after a rules answer.
2. Timescale passages in the stored copies (local replay, `@v1`):
   * `awaabs-law-phase-1-guidance-2025@v1#0006` (1.4 requirements): 24 hours at offset 265, 10 working days at 369, 3 working days at 507, 5 working days at 606.
   * `awaabs-law-regulations-2025@v1#0018` (page 16 explanatory material): 24 hours at 695, 10 working days at 1,268, 3 working days at 2,437, 5 working days at 2,810.
   * Other timescale passages: guidance `#0027`, `#0039`, `#0059`; regulations `#0011`.
3. Root cause of the weak model answer: `ReferenceGrounding._ground` hands the model only the first 700 characters of each passage (`MAX_EXCERPT_CHARS`), and keeps one passage per source. For the regulation, `#0006` (page 4) holds definitions and no timescale. The model correctly reports that the supplied excerpts do not state the requirement. The source check (`unsupported_claims`) compares numbers and status words with the cited text, so a draft that states 10 and 5 without support in its excerpts fails it. The check works as intended and is not loosened.
4. Why case context appears to change retrieval: it does not for the model call (both entry points call `references(skill, masked)`). The difference is the rules fallback: `_rules_answer` returns case-card text and `_ground_rules` then attaches the topic-query passages, so the case page shows `#0061`/`#0018` while the home page shows the model's `#0006` set.
5. Fallback gap: three paths answer a law question with case-card text or a generic message: meter held (`SPEND_HELD_FALLBACK`, then `grounded_answer`), rejected draft (`UNGROUNDED`, then `_rules_answer`) and provider failure (`FALLBACK`).
6. Latency: `_ground` calls `search(limit=30)`, which runs the index query and one `_provision` query per result (up to 30), then up to 3 further `provision()` reads. The chat flow runs `_ground` at least twice per question (before the model call and again to detect a scope change). Model time was 4.6 s of 22.5 s in the rehearsal trace; the live runs above took 38 s and 88 s, with large variance outside the model.
7. Duplicate line: `_resident_decision_gate` appends the same message once per measure.
8. Conversation id: the thread id is in `consumption.thread_id`, but the chat panel never shows it.
9. Local replay with an expanded query ("investigate significant hazard emergency hazard working days 24 hours safety work" added to the question) ranks guidance `#0006` (all three timescales) and regulations `#0018` first.

## Not provable

The rejected case-page draft cannot be logged by passage id: the withhold log is content-free by design (counts and classes), and Application Insights holds no `chat-withheld` trace for the last 3 hours. "Draft wrong or check too strict" is inferred from findings 3 and 4, not observed.

## Acceptance criteria status before the change

| Criterion | State |
|---|---|
| 3 runs from each entry point, 1 call, source check pass, 3 timescales each cited | Not met (both entry points fail, see Evidence) |
| Rules fallback never answers a law question with case-card text | Not met |
| Latency measured and reduced or covered by a SAY line | Measured; reduction and runbook line pending |
| Conversation id on each chat answer | Not met |
| Duplicate "Resident decision" line removed | Not met |
