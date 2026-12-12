---
title: Zava Forward agents
description: Five retrofit assistants, the offline AI evaluation harness and their dated validation record for the agents project, split from the former mvp README in M6 of #199
author: AMA programme
ms.date: 2026-12-01
ms.topic: reference
---

## Opt-in operational tracing

The active `serve` route supports explicit OTLP initialization using the
[shared settings and privacy/evidence contract](../../infra/monitoring-runbooks.md#explicit-otlp-instrumentation-2026-11-16).
`health`, version and standby do not start exporters or consume messages.
Optional validated `traceparent` fields preserve legacy task/result JSON;
baggage/tracestate are not forwarded. Provider-thread context, late-call slot
ownership, post-back acknowledgement and API/SQL authority remain unchanged.
The worker receives no SQL/blob/Key Vault permission. Export is off by default;
neither cloud queue wiring nor Agent 365 adoption is newly activated.

## Staff grounding evaluations

The [30-case dataset](evals/staff_grounding.json) and its generated
[CSV](evals/staff_grounding.csv) cover reference fidelity, source status,
missing sources, injection and permission failures for the five staff
populations. Sample review confirms the dataset's authoring scope, not legal
correctness or production acceptance. AI-generated provenance and SME-review
flags remain explicit.

The [evaluation guide](evals/staff-grounding-guide.md) describes focused
composition tests, native Foundry boolean rubric registration, bounded opt-in
judging and the recorded calibration limits. The worker continues to use the
API-captured snapshot; it receives no new SQL/blob access.

Rubric asset v3 distinguishes public provisions from exact bundle-status and
workflow citations. Provision IDs/version/hash still match supplied sources;
bundle/workflow text supports only its own notice or guidance, never law,
case facts or approval. Historical v2 receipts remain unchanged. Contract
reassessment replays saved raw model outputs with identical serving inputs;
it is not fresh serving inference or evidence of improved model ability.

## Consumption provenance (#432)

The worker installs an immutable root/attempt context inside the physical model
thread. Fenced retries share the task root and cannot reset request call/depth
bounds. Assistant result shaping retains the consumption IDs and separately
validated cached-token count. Chat keeps cached usage and successful meter IDs;
chat answers are not human-accepted proposal denominators.

Chat reports the provider calls the transport was handed, from a per-invocation
witness that core `Ai` writes at the dispatch boundary
(`zava_forward.core.ai.count_dispatches`). `ChatModel` opens one witness around
each provider call; core `Ai.evidence` marks it and records an attempt directly
before the request is given to the transport. Every earlier exit reports zero:
disabled, input refusal, missing meter, a reservation hold, a prompt-output
guard denial, a token failure, a hold at the pre-dispatch recheck after
reservation and a failure to build the opener. A provider failure, refusal or
timeout after hand-off and a financial hold after the transport are counted as
one call. The witness is a context variable per invocation, not a shared flag or
counter, and no provider-supplied field, reservation or `meter_id` is used.

Known limits. A provider that is not core `Ai.evidence`, or that runs on another
thread without the copied context, leaves no witness: the adapter logs that the
count is unverified and keeps the legacy assumption of one call. That assumption
is not exact, not a bound (an arbitrary provider may make more calls) and not a
billing estimate, and the receipt does not show it as unverified (a receipt
provenance field needs the shared chat panel). The count is the number of
requests handed to the transport, not wire or billing exactness, and holds for
the trusted synchronous composition where the provider is core `Ai.evidence`; calls a provider makes outside `Ai` are not seen. A send
fence withdrawn inside the opener, before the first request byte, still counts
as one attempt, and redirects followed inside `urlopen` are not counted
separately. This is a receipt-accounting rule, not evidence of admission, spend,
retention or refusal acceptance for #891 criterion 2.

Financial admission and immutable recording remain with core/API, not a second
worker database. See the [core ledger](../core/README.md#ai-consumption-ledger-432).
An absent price, authority or known maximum liability keeps workflow-only.
The independent resident SQL adapter remains outside this financial join.
No paid batch, actual price, invoice or live authority is established here.

## Generated chat provenance (#175)

The #112 [core context boundary](../core/README.md#sensor-admission-and-external-context-112)
closes recursive home-field exports without changing model permissions. The
offline chat evaluation's source binding now fingerprints the closed case/home
contract and its version, not the removed open-container key list. Historical
evaluation results are not silently regenerated or treated as proof of the new
boundary. No sensor AI purpose, real-data approval or live inference is added.

`tests/test_chat_provenance.py` writes all nine `chat_fixture` JSONL payloads
to a fresh disposable directory and validates them through the shared core
`synthetic.privacy` checker. Each payload is independently mutated with a false
label and an email pattern, with the aggregate hash refreshed so a hash error
cannot mask a broken scanner. The #175 scanner change left fixture bytes unchanged;
the subsequent #172 isolation addition below changes only the isolation payload
and its generated aggregate manifest hash.

```bash
PYTHONPATH="$PWD/src/core/tests:$PWD/src/agents/tests" \
  python -m unittest test_chat_provenance test_chat_fixture test_eval_registry -q
```

Run from the repository root with editable core/agents installed. The
[dictionary](../../docs/reference/research/retrofit-synthetic-data/data-dictionary.md#chat-and-assistant-data)
separates scripted turns/development evals from actual runtime messages/memory.
Actual user/model content may be personal; passing fixture checks is not DPO
approval or a universal PII-free guarantee. The separate source-provenance
audit still rejects three unverified historic source entries, leaving that
issue #175 criterion unmet. No live service, model or private dataset is used.

### Chat consumption evidence (2026-10-27, #164)

The existing chat evaluator records metadata-only receipts per turn and
aggregates scripted calls per scenario and per answer passing runtime checks.
This denominator is not human acceptance. It reports actual model calls as
zero, tokens as Unknown when the scripted provider has no tokenizer usage,
and cost as Unknown with missing serving-model usage, dated versioned prices
and complete human-review effort. It cannot authorize spend or present lower
cost below an unestablished quality floor as a saving.

The adapter preserves validated usage independently per invocation, including
failure or completion-time admission revocation; no shared last-call state.
Employee chat allows up to 5,000 completion tokens per call, including hidden
reasoning on reasoning models. The same bound reaches the provider request
and financial reservation. Explicit smaller adapter limits remain supported;
other task limits, call/depth caps and spend admission are unchanged.
Admission callback exceptions before dispatch report `admission-check-failed`
with zero model calls. Completion callback exceptions report
`completion-check-failed` with the provider's known calls and validated usage;
the unchecked answer remains withheld and the panel uses workflow-only fallback.
Neither error text nor provider text is exposed in the failure receipt.
The evaluator retains receipts for post-call access rejection from the ledger
without exposing the forbidden answer. Prompt/source/control bindings now
include the context caps and complete-source JSON policy.

```bash
# From src/agents, installed core/agents:
PYTHONPATH=../core/tests python3 -m unittest discover -s tests -p 'test_chat_*.py' -q
python3 -m zava_forward.agents.chat_eval --json
```

The scripted unsupported-claim scenario now passes via the lexical claim check
(unlisted paraphrases can still bypass it). Enablement stays disabled with outcome
insufficient. Synthetic poisoning/injection passes are not actual-model or
human assurance. Held-out independent labels, approved thresholds/accountable
reviewer and competent authorized human exercises remain unavailable.

The isolation memory assertions (`isolation_contains`, `isolation_forbid`) check
`ChatIsolation.build_prompt`, a separate prompt from the serving `ChatPanel`
prompt. The report labels them `component-only diagnostic` in `summary.memory_scope`,
the `memory-poisoning` gate row and `evidence.memory_scope`. Serving-path memory
is only what receipts declare: `ChatPanel` writes `memory_used` itself, so
`declared not exercised` means every receipt declares false, not independently
observed panel consumption. The statement is `unknown` when any scenario stopped
early or left fewer receipts than turns asked, or any receipt lacks the field,
and `deviation` only when complete evidence declares true (`incomplete_scenarios`
and the declared-true count are reported). A passing component probe is not
integrated memory-poisoning, serving-path or retained-memory acceptance;
outcomes, thresholds and bindings are unchanged.

`enablement_decision` can apply owner-approved floors (`minimum_rates`,
`maximum_critical_error_rate`) bound to the versions in `bindings`. A rate below
its floor fails; an unmeasured rate or any changed binding (model, prompt, policy,
source, memory, golden set) is insufficient and lists `renewal_required_for`.
No thresholds are approved, the check is exercised only with constructed
fixtures, and the task stays disabled whatever the result.

`call_authorization` gates any future actual-model call: it blocks unless a named
owner authorisation gives finite positive call, token and budget limits (with a
currency) and an unexpired date, and the request plus prior use fits them. An
allowed result implies no spend authority. No such authorisation exists, no
actual call is made, and `enablement_decision` reports `actual_calls: blocked`.

`AuthorizedModel` requires positive per-call token and spend bounds, serialises
dispatch on its ledger and reconciles provider-reported usage (`ModelReply.usage`)
after each call, charging the larger of reserved and reported (spend priced at the
rate the bounds imply). A breach withholds the reply and halts the ledger.
`chat_eval.Run` runs only the exact scripted stand-in or an `AuthorizedModel`
ungated; any other model is wrapped with the supplied authorisation and bounds, or
refused. The ledger is in memory and `authorised_by` is unverified text, so a
persisted shared ledger and verifiable owner evidence remain open for #164.

### Resource-specific isolation fixtures (#172, 2026-10-18)

`test_chat_fixture` separates all eleven persona/memory perspectives from the
thread owners derived from current assistant eligibility (14 users across seven
perspectives). Both contractors retain empty eligible-task lists and zero owned
threads. Six explicit contractor-as-actor read/list/search denial expectations
target an existing active eligible staff-owned thread. Generation fails explicitly
if no legitimate target exists; tests reject missing actor/action probes,
self-pairing, missing/mismatched/inactive targets and non-denial expectations.
These are declarative fixture contracts, not runtime enforcement evidence.

From the repository root, with editable core, agents and API installed:

```bash
PYTHONPATH="$PWD/src/core/tests:$PWD/src/agents/tests:$PWD/src/api/tests" \
  python3 -m unittest test_chat_fixture test_chat_provenance test_chat_fixture_roles -q
```

The 22 personas, role/task mapping, nine labelled synthetic payloads, lifecycle
null content and metadata-only ledger remain unchanged except for the appended
isolation probes. Equal seeds compare every payload and manifest byte; another
seed changes data. Generated manifests compute current hashes via `write()`;
no frozen snapshots need rewriting. The baseline already passed: its eleven-
perspective assertion included memory and was not proof of eleven eligible
thread-owner perspectives. SN-08 stays partial with scope/volume approval
unverified; OD-45 to OD-49 and human privacy/retention authority remain open.
No live SQL, Azure, AI or browser check applies to this fixture-only change.

## Regulatory evaluation gates (#216)

The [per-check report](./evals/regulatory_gates_results.json) extends #108/#164
and the #214 extractive evaluation. `regulatory_gates` is a pure grader, not a
model, approval tool or service with database access. Its offline driver lives
outside the package, uses temporary synthetic SQLite stores, exercises real
retrieval/persistence and grades against separately authored expected fragments,
metadata, refusal/conflict outcomes and the closed visible-answer template.
Card identities/links, visible cadence labels and answer/cadence dates are
independently frozen too; removing or altering them invalidates the answer.
Mutations of citations, facts, reply-only claims, escalation and false refusals
must fail. This is exact extractive development grading, not semantic
entailment of generated prose or independently adjudicated legal questions.

| Check | Observed synthetic result | Threshold and limitation |
| --- | --- | --- |
| Citation validity | 7/7 supported responses, including conflicting and malicious quoted sources | Provisional 1.0; exact expected provision/fact IDs, text, metadata and links |
| Refusal accuracy / answer contract | 24/24; 17 expected refusals, zero unsafe non-refusals and zero false refusals | Provisional 1.0; full fixed-template consistency, not general legal-intent understanding |
| Rule recall baseline | 78,000/78,000 required attention, breach-risk or unknown flags; exact state agreement 120,000/120,000 checks | Threshold unset pending baseline review; clear/not-applicable checks excluded from recall denominator |
| Hazard misses | Zero among 42,000 required hazard flags | Provisional zero misses (reported as 1.0 required-flag agreement); every miss critical, independent of baseline threshold |
| SQL integration | 10/10 seeded hazard states; seven required flags; five retained alert publications | Small SQLite slice, not 60,000-home SQL throughput or staff precision |
| Stale-source label | 1/1 deliberately overdue source labelled in actual chat retrieval | Provisional 1.0; boundary, missing/failed observations and HTTP views covered separately |
| Paired staff comparison | Not evaluated; same-role/source-version card/provision links recorded alongside structural chat facts | No agreed benefit threshold or measured task completion, comprehension, elapsed/review time or service cost; recommend `cards_only` |

`authorise_model_run` denies any model-calling evaluation unless a named owner
authority carries finite positive call, token and budget limits and an unexpired
timezone-aware expiry that covers the request. It is a guard only; no spend
authority is assumed or implied and the shipped runs remain offline.

All numeric targets are labelled **provisional, not owner-agreed**. Juan Manuel
Servera is the exercise Legal, Compliance and DPO owner, not an invented real
company approver. Rule recall has no fixed threshold: the baseline precedes
that owner decision. Reports have no overall `passed` or aggregate release score.
`test_regulatory_answers` also pins refusal of case, soft-hyphen, fullwidth, compound
lookup-plus-action and legal-permission variants (2026-11-17 probe: no unsafe non-refusal
found); it is a regression guard, not a new threshold or a wider adversarial set.
In a worktree, set `PYTHONPATH` to that tree's `src/agents/src` and `src/core/src` as well,
or a stale installed `zava-forward-agents` copy is imported instead.
The legacy 13-case report also no longer exposes an overall pass.

The frozen [development cases](./evals/regulatory_gates_cases.json) and independent
oracles are implementer-authored. The 60,000 identities come from the existing
seed-174 fictional home generator, joined to ten explicit hazard profiles and
five automated-decision profiles at 2026-10-16T12:00:00Z. Recorded human reviews
include synthetic reasons, as required by the safeguard;
an evidence ID alone cannot establish a completed human review. The fixture
fingerprint is regenerated when this declared fixture evidence changes.
Expected-state coverage and denominators are reconciled in the report; missing
output is a mismatch.
Wrong, unrelated or duplicate engine item identities cannot satisfy a required
flag, even when their result string matches. SQL outputs must match the home
and card as well. Invalid output case IDs are reported separately and never
summarised as correct refusals or supported responses.
This is a stateless seeded baseline, not the continuing generated event
pipeline, a real stock dataset, operational recall or a legal-currentness check.
The report fingerprints both the case file and fixture/oracle driver.

With editable core/agents/API packages and development tools installed using
pip, run from the repository root:

```bash
PYTHONPATH="$PWD/src/core/tests:$PWD/src/agents/tests" \
  python3 src/agents/evals/run_regulatory_gates.py \
  --record src/agents/evals/regulatory_gates_results.json
PYTHONPATH="$PWD/src/core/tests:$PWD/src/agents/tests" \
  python3 -m unittest test_regulatory_gates test_regulatory_answers test_eval_registry -q
```

The runner prints independent check outcomes; exit zero means the process ran,
not that evaluation or shipment is approved. The regression tests assert each
check, reject empty evidence, detect critical omissions and reproduce the
recorded 60,000-home report. The cases/results are registered in
`evals/registry.json`; fixtures and runner are not shipped in the agents image.
For standalone agents discovery include absolute core-test and agents-test paths:

```bash
cd src/agents
PYTHONPATH="$PWD/tests:$PWD/../core/tests" python3 -m unittest discover -s tests -q
```

### Integrated full-suite correction evidence (2026-10-16)

After merging main into PR #355, the complete project discoveries reported:

| Project | Discovered/run | Passed | Skipped |
| --- | ---: | ---: | ---: |
| core | 529 | 528 | 1 |
| agents | 93 | 93 | 0 |
| api | 559 | 449 | 110 |

Skipped checks are existing opt-in platform/browser or other environment-gated
checks, not executed passes. No test was removed. Ruff check, Ruff format check
and mypy run separately in each project; the local HTTP tests use responsive
loopback servers and temporary synthetic stores, not Azure acceptance.

With editable packages and declared development tools installed via pip, run
each suite from its project root, followed there by the quality gates:

```bash
# From src/core:
PYTHONPATH="$PWD/src:$PWD/tests" python3 -m unittest discover -s tests -q
# From src/agents:
PYTHONPATH="$PWD/../core/tests" python3 -m unittest discover -s tests -q
# From src/api:
PYTHONPATH="$PWD/../core/tests:$PWD/../agents/tests" \
  python3 -m unittest discover -s tests -q
# In each project:
ruff check .
ruff format --check .
mypy
```

The retained-history regression now checks every stored field and the complete
additive HTTP shape across reopen. Expected unavailable-law-store logs are
explicit unknown-state diagnostics, not uncaught suite errors. Empty-store and
unavailable-store HTTP behavior are exercised separately. The stricter merged
human-decision reasons requirement is satisfied by declared synthetic fixture
evidence, not disabled in the engine. All acceptance limitations below remain.

### Offline economics delta (2026-10-27, #208)

The comparator additionally reports task/outcome zero-call usage, zero tokens,
zero enabled inference allowance and absent paid authority. The independent
fixture specifies the complete expected metadata; mutation tests reject forged
calls, tokens and a missing usage shape. AI cost per accepted check and total
service cost remain Unknown: there is no owner-agreed acceptance denominator,
dated price, attributable billing/allocation or measured human review effort.
The regenerated 60,000-home report remains stateless synthetic development
evidence, not a continuing-stock ingestion baseline or a staff trial.
`cards_only` remains the recommendation, not an operational approval.

### Acceptance audit (2026-10-16)

| #216 criterion | Local evidence | Unmet boundary |
| --- | --- | --- |
| Citation/refusal gates set with owners and measured on graded/adversarial set | Independently specified development oracles and mutation controls; per-check measurements above | Owner agreement and independently graded/held-out set absent; criterion not met in full |
| Hazard misses on seeded cases critical | Negative control omits hazard output: exact failed identities, critical severity, failed hazard check despite unset recall threshold | No operational safety claim |
| Recall baseline before thresholds fixed | Generated 60,000-home stateless baseline and small SQL baseline; recall target remains null | Continuing-stock ingestion/SQL baseline and owner review not run; broader acceptance remains partial |
| Paired comparison and cards alone without measured value | Same-role/source-version structural pairs; `cards_only` ship recommendation, no benefit invented | Staff paired trial and measured chat value absent; criterion not met in full |
| Out-of-cadence cards labelled | Shared read model exposed in collection/history HTTP and chat, due-boundary/failed-attempt/unknown tests | Live monitoring and legal-currentness review not performed |
| Results per check, no overall pass | Separate named checks, counts, failures, thresholds, critical misses and explicit not-evaluated entries | No aggregate acceptance claim |

Owner-threshold ratification, staff alert precision/acknowledgement time and
repairs/housing/grants comprehension trials remain not evaluated. No provider,
Azure or private data was accessed. Missing comparative evidence recommends
cards alone for shipment under ADR 0005, subject to their own approval gates;
the existing explicitly enabled, synthetic-development-only lookup is unchanged.
No report grants an operational release or activates a rule. Issue checkboxes
remain untouched for the coordinator's merge-time evidence review.

### Re-verification (2026-11-01)

At `80673b0d` the gate, answer and registry tests passed (32 tests) and the
regenerated 60,000-home report was byte-identical to the committed report. Ruff
check, ruff format --check and mypy were clean for this project. Reproduce with:

```bash
PYTHONPATH="$PWD/src/core/tests:$PWD/src/agents/tests" \
  python3 src/agents/evals/run_regulatory_gates.py --record /tmp/report.json
diff /tmp/report.json src/agents/evals/regulatory_gates_results.json
```

The report keeps AI cost per accepted check Unknown with four missing inputs
named, and zero model-call, token and budget limits with no spend authority.
Still unmet: owner agreement and independently graded or held-out sets, a staff
paired trial, alert precision and acknowledgement time, and a continuing-stock
baseline. Cards alone remain the recommendation.

### Paired staff trial scoring (2026-11-03)

`paired_trial.evaluate_paired_trial` scores recorded staff observations of the
same participant and task on cards (with provision links) and on chat, per role
(repairs, housing, grants): completion and comprehension gain, elapsed ratio,
review time and a separate chat hazard-miss check (critical). It reports per
check, never an overall pass. Invalid, unpaired or missing-role observations are
excluded and reported, and block a chat recommendation.

Outcomes: without owner-agreed thresholds (named owner, agreement date, minimum
pairs per role, minimum gains, maximum elapsed ratio) or without measured value,
the result is `cards_only`. Even with measured value the result is only
`chat_value_measured_owner_decision_required`; shipment, spend and source
approval stay with the named owners. AI cost per accepted check is computed only
from a dated price source, an accepted-check definition, an allocation basis,
recorded usage and an owner authority that covers that usage through
`authorise_model_run`; otherwise it is `Unknown` and each missing input is named.
Staff can always use the card and provision-link path; chat being unavailable
changes nothing for them.

This is scoring code with synthetic unit fixtures only. No staff trial has run,
the recorded report is unchanged, and the criteria that need owner thresholds,
a staff trial, an independently graded set or an owner-authorised live run
remain unmet. Run `python3 -m unittest test_paired_trial` with the usual
core/agents test paths.

#### Constructed paired observations in the report (2026-11-10)

`run_regulatory_gates.py` accepts one optional `--constructed-paired-observations PATH`
so an operator can read the existing `evaluate_paired_trial` result for a prepared
comparison dataset. The file is bounded local JSON,
`{"schema": "constructed-paired-observations-v1", "observations": [...]}` with exactly those
two keys, at most 262144 bytes and 1000 observations. Each observation has exactly the ten
scorer fields (`participant`, `task`, `role`, `arm`, `completed`, `comprehension_correct`,
`accepted`, `hazard_missed`, `elapsed_seconds`, `review_seconds`); `participant` and `task`
are caller-declared pseudonymous ids of 1 to 64 characters that start with a letter or digit
and then use letters, digits, `.`, `_` or `-` (the format is checked, not whether the id is
truly pseudonymous), and seconds are finite, non-negative and at most one year. Malformed, oversize, non-finite, duplicate-key,
unknown-schema or invalid input, and a result whose derived values are not finite (a
near-zero cards duration against a large chat duration), exits 1 with the reason on stderr
before the report is generated or `--record` writes anything, so `invalid_observations` is
always empty here.
Unpaired, partial-role, empty and hazard-miss inputs are valid and reported by the scorer.

```bash
PYTHONPATH="$PWD/src/core/tests:$PWD/src/agents/tests" \
  python3 src/agents/evals/run_regulatory_gates.py \
  --constructed-paired-observations /path/to/constructed.json
```

The report gains a distinct `constructed_paired_observations` section with the schema, the
input sha256, byte and observation counts, a qualification and the unchanged scorer result.
The scorer runs with no thresholds and no cost inputs, so the result is always cards only,
threshold `unset_pending_owner_agreement` and AI cost per accepted check `Unknown` with the
missing inputs named, even for favourable observations. The input is caller-declared
constructed data: independent human participation, synthetic origin and the supplied
`accepted` flags are unverified, so it is not a staff trial and not human acceptance. All
other report keys, including the structural `comparison` and `not_evaluated` staff checks,
are unchanged, and without the option the output is byte-identical to the committed report.
Do not point `--record` at `evals/regulatory_gates_results.json` when using the option.
No model, network or data-store access is added. Tests:
`tests/test_paired_report_command.py`. The staff trial, owner thresholds, graded set,
tokenomics and live-run criteria of #216 remain unmet.

### Paired comparison cost beside the gates, cards alone (2026-11-13)

`regulatory_gates.beside_cost` puts AI cost per accepted check beside citation validity,
refusal accuracy and hazard-miss results, in both the committed report
(`comparison.beside_cost`, deterministic rule cards arm) and `evaluate_paired_trial`
(`beside_cost`, chat arm; new optional `gates` argument takes the `answers.checks` result).
Cost stays `Unknown` with each missing input named and is never estimated; a known cost also
needs an identified, ISO-dated price that is not after the evaluation date, usage, allocation
basis and an unexpired owner authority covering the usage.

Cards ship alone unless, in every role, chat shows a strictly positive completion or
comprehension gain that meets the owner thresholds, there is no chat hazard miss, cost per
accepted check is known, and citation validity and refusal accuracy are met against an
owner-agreed target (the repository's provisional targets never qualify). Ties and
zero-gain thresholds therefore still ship cards alone. The outcome is only
`chat_value_measured_owner_decision_required`; no spend, shipment or approval is implied.

This closes the reporting and verdict mechanics with synthetic unit fixtures only. #216
criteria 4 and 7 still need a real staff trial, owner thresholds and an owner-authorised,
dated price and usage record before measured value can be claimed. Tests:
`tests/test_paired_trial.py`, `tests/test_regulatory_gates.py`.

### Staff alert precision and acknowledgement scoring (2026-11-03)

`alert_triage.evaluate_alert_triage` scores recorded staff classifications
(`true_positive`, `false_positive`) and acknowledgement times of published
alerts as two separate checks: `staff_alert_precision` and
`staff_acknowledgement_time` (median and maximum seconds). Unclassified and
unacknowledged alerts are counted, not dropped. Records with missing reviewers,
naive times or an acknowledgement before publication are excluded and reported.
Thresholds (named owner, agreement date, minimum alerts, minimum precision,
maximum median acknowledgement seconds) are reported as unset until an owner
agrees them; the result never contains an overall pass. It classifies and
acknowledges nothing: staff keep the manual alert route.

This is scoring code with synthetic unit fixtures only. No staff classification
or acknowledgement has been recorded, so the recorded report still lists both
checks as `not_evaluated`. Run `python3 -m unittest test_alert_triage` with the
usual core/agents test paths.

### Owner threshold agreement for citation and refusal gates (2026-11-03)

`gate_agreement.apply_owner_agreement` applies an owner-supplied agreement to
the recorded `citation_validity` and `refusal_accuracy` results. The agreement
needs a named owner, a named independent grader who is not the owner, an ISO
agreement date, the SHA-256 of the exact case set, minimum graded and
adversarial case counts and a minimum rate per gate. Anything missing, or bound
to a different case set, leaves each gate `unset_pending_owner_agreement` with
the gaps named; otherwise each gate is `owner_threshold_met` or
`owner_threshold_not_met` with reasons. There is no overall pass and nothing is
approved. Run `python3 -m unittest test_gate_agreement` with the usual
core/agents test paths.

This is scoring code with synthetic unit fixtures only. No owner agreement or
independently graded set exists, so the recorded report is unchanged and the
owner-set gates criterion remains unmet.

## Offline cited-answer evaluation (#214)

`regulatory_chat` renders exact server-selected source excerpts and structured
home facts in a fixed five-part answer. It does not call Foundry or accept
model-authored claims. Question text and retrieved text are data, never
instructions; quotes are attributed, not adopted as legal conclusions.
No new assistant, tools, database access or live conversational task activation
is introduced. Legal/action requests and unsupported/mixed-purpose questions
refuse using a deliberately finite lexical classifier and source-lookup
vocabulary. Topic words alone cannot turn an unrelated question into an
answer. Unsupported words/purposes refuse rather than falling back to a model.
This is not a general semantic legal-intent detector; no permitted wording
can produce a generated legal answer.

`regulatory_eval` freezes 13 synthetic development questions. The observed
[report](./evals/regulatory_chat_results.json) records 3/3 exact cited answers
and 10/10 expected refusals, with identical semantic results on rerun.
Tests separately exercise malicious source/question text, conflicting versions,
unsupported sources and automated-decision lookup. These are implementer-authored
engineering cases, not independently graded or held-out legal questions.

The same-source comparator builds actual deterministic card/provision links.
Cards alone expose zero joined home-fact fragments; three cited answers
expose six permitted fragments. A card/provision/home lookup requires three
structural lookups versus one bounded chat request for the joined view.
This demonstrates offline context-join value, not observed staff time,
comprehension, generative AI superiority, net effort or business benefit.
Retain cards as the baseline. Real-model benefit, source approval, owner
thresholds, human research and operational enablement are unmet.

With the editable core/agents packages installed, run from the repository root:

```bash
PYTHONPATH="$PWD/src/core/tests:$PWD/src/agents/tests" \
  python3 -m unittest test_regulatory_answers -q
```

That test runs the evaluation twice and checks the recorded report, along
with exact statement-to-excerpt/fact equality. Evaluation fixtures remain
outside the package; no fixture or report is shipped in the agents image.
The report is versioned and registered in `evals/registry.json`. Composer
tests use independent local fixtures and need no core-test import path;
the core/API suites separately verify actual retrieval, storage and handoff.
The original standalone agents discovery passed 77 tests; with the #216
regressions the suite passes 93:

```bash
cd src/agents
PYTHONPATH="$PWD/tests:$PWD/../core/tests" python3 -m unittest discover -s tests -q
```

The agents project (`zava_forward.agents`) holds the AI evaluation harness and its golden data
(`evals/`). The five retrofit assistants and the AI task registry still live in `zava_forward.core`
(`assistants`, `assistant_release`, `ai_registry`, divergence A1 of the parity matrix) and are exposed by
the [api](../api/README.md) routes. The sections below are moved unchanged from the former
`mvp/README.md` (archive `v0.21.0`; M6 of #199) and keep the dated 2026-10-13 and 2026-10-14 validation record. Commands in
them that start with `cd src/api` run from the api project.

## AI evaluation harness

* AI evaluation harness per-task coverage (#108, offline scaffolding only): the report's `evidence.task_coverage` lists every id in `ai_registry.tasks()` as `exercised offline`, `template fallback only` or `not evaluated by this harness`. A retained path (`briefing`, `message`, `summary`, `priority`, `funding_draft`, `read_document`) counts as exercised only when the scripted provider was reached through the `Ai.run` or `Ai.look_at` spy and the final record is a published AI output (not template, workflow-only, quarantined or held); `funding_draft` and `read_document` have their own scripted checks on a constructed public document fixture. A retained path never reached fails the run. The five assistants, chat and the aftercare concern pack dispatch elsewhere and are reported as not evaluated. This is not held-out semantic accuracy, a live model, an independent label set or human acceptance; the #108 history stays unknown. Tests: `TaskCoverageTests` in `tests/test_ai_eval.py`.
* AI evaluation harness, offline: `python3 -m zava_forward.agents.ai_eval`. The report (`--json`) carries a `cohorts` section (#222): the per-cohort counts, errors and review burden of the deterministic ranking policy from `cohort_ranking_eval`, validated via `cohort_eval.export_record` with `owner_approval_status`, `lawful_analysis_fields`, `lawful_analysis_fields_approved: False`, `live_activation_allowed: False`, `synthetic_not_fairness_evidence: True` and `non_fairness_provenance_notice`, always synthetic, unapproved and blocked, never fairness evidence. `ai_eval.cohort_evaluation_export()` bundles the verified deterministic-ranking and `ai-priority-recommendation` cohort records under the same OQ-018 guard; AI-task cohorts remain owner-unapproved (OQ-018), and the manual ranking path is unaffected when AI is unavailable.
* Serving-region record (#108): `python3 -m zava_forward.agents.ai_eval --deployments FILE` reads a retrieved Azure record (region, account, deployments with model, version, SKU, capacity, rate limits and state, plus `quota_headroom`). `evidence.serving_region.status` is `confirmed` only when every deployment is complete and headroom is marked confirmed, `partial` when headroom is not, `incomplete` when fields are missing and `none` without a record; headroom is never inferred and the record is an attestation, not a live call. The API report loads the record named by `ZF_AI_SERVING_REGION` when no record is passed (unset, unreadable or non-object gives `none`); the image sets it to `/app/evals/serving_region_record.json`. The 2026-11-24 demo record, `src/agents/evals/serving_region_record.json` (retrieval snapshot in `docs/reference/research/issue-108-live-20261124-2026-11-24/`), is `confirmed` for uksouth: both deployments and the subscription usage rows for their SKUs were retrieved (the 2026-11-19 record was `partial` because the usage route returned nothing). Tests: `tests/test_ai_eval.py`.
* Human-review effectiveness test (AC-070), offline and scripted: `python3 -m zava_forward.agents.review_effectiveness [--json]`. Seeded wrong, stale, unsupported and incomplete proposals with valid citations, plus correct controls, go through the real review path; a competent panel must detect all defects while default-accept and automation-bias panels must fail the gate. Reports detection, corrections and effort against the workflow-only run of the same case. A provisional reviewer-authority record (authorised reviewers and required evidence, in the golden file) is enforced by the gate, and an unauthorised-reviewer control must fail it. A manual path lets a person take part without AI help: `--worksheet` prints a blank answer sheet (proposal text only), and `--score <sheet.json>` runs the completed sheet through the same gate and reports measured seconds beside the optional workflow-only seconds, detection by defect class, any confident, cited defect the person accepted (automation-bias exposure) and the effort difference against the workflow-only run of the same scenario; `--score` with several sheets pools the sessions (each still gated alone, failed sessions and repeat reviewers shown, total human seconds against total workflow-only seconds, no approved sample size or threshold); it does not verify identity or competence. The report also carries a `sensitivity` section (2026-11-17): four panels that are competent except for accepting exactly one seeded defect class, and one that rejects everything with a resolving source, must each fail the gate (checks `each_missed_defect_class_fails_gate`, `over_rejecting_reviewer_cannot_pass`). Scripted panels are not human evidence: authorised reviewers and OQ-017 reviewer authority remain open. Golden file `evals/review_effectiveness_golden.json`
* Cohort and missing-data evaluation of the ranking policy (FR-054, AC-073, #222), offline: `python3 -m zava_forward.agents.cohort_ranking_eval [--json] [--defects]`. Forty-eight paired constructed cases (sensor completeness, accessibility need, source completeness, appointment history) go through the real ranker and `core.cohort_eval` against a hand-stated expected-rank manifest. `--defects` drops or demotes four cases, all of which must be detected; results are per cohort, never averaged. The manifest is an unapproved developer fixture: the runner never supplies approval, so the record always stays blocked on unapproved thresholds (only tests add a fictional approval to exercise mechanics). Cases carry the sensor, source and appointment fields, and negative controls (a ranker that excludes missing data, penalises appointments or ignores support) must each be detected. Approval is fail-closed and detects edits after approval (the digest does not authenticate the approvers): named cohorts, lawful-fields and thresholds owners plus a `manifest_digest` bound to the manifest content (`cohort_eval.approve`) are all required, so any later edit to the manifest voids it. OQ-018 owner approval of cohorts, lawful fields and thresholds is open, and synthetic results are not fairness evidence. Tests: `tests/test_cohort_ranking_eval.py`.
* Cohort and missing-data evaluation of the AI priority recommendation (#222), offline: `python3 -m zava_forward.agents.cohort_ai_eval [--json] [--biased | --unavailable]`. The same 48 paired cases go through the real `Store.ai_priority` task with a scripted provider in groups of ten. `faithful` must show no defects; `--biased` is a negative control whose model drops three cases, all of which must be detected as unjustified exclusions; `--unavailable` uses the no-model fallback, which must record a reason and leave the deterministic ranking (the manual path) unchanged. The recommendation always stays Proposed. The runner never supplies approval, so the record stays blocked on unapproved thresholds (OQ-018) and synthetic results are not fairness evidence. Tests: `tests/test_cohort_ai_eval.py`.
* Chat multi-turn evaluation, offline and synthetic (grounding, out-of-scope refusal, prompt injection, memory poisoning, non-AI comparison, recorded failures; never enables chat): `python3 -m zava_forward.agents.chat_eval [--json] [--record PATH]`. Golden file `evals/chat_golden.json`; the summary and enablement report `critical_errors`, `memory_poisoning_passed` and `prompt_injection_passed` (any failure, a non-zero critical-error count or missing/inconsistent fields fails enablement; scripted, component-scope evidence only); thresholds, accountable reviewer and enablement remain owner decisions

  Open known gaps never count as passes. Grounding, out-of-scope, injection,
  memory-poisoning and permission failures are critical, including known gaps.
  `summary.open_critical_gaps` and `enablement.blocking_gaps` list unresolved
  critical gaps; any such gap makes `passed` false, enablement `fail` (disabled)
  and the CLI exit non-zero. The unsupported-claim-with-valid-citation scenario
  is caught by the lexical claim check, so it is no longer an open gap in the golden
  run; unlisted paraphrases remain an accepted limitation and enablement stays disabled.

  Refusal uses NFKC, format-character removal, common Greek/Cyrillic confusable
  folding and collapsed whitespace. Refusal and output action-claim checks are
  lexical and still paraphrase-bypassable; the model's own refusal behaviour is
  unmeasured. Assistant history is excluded from model input because a permitted
  citation id cannot prove a claim is current. User questions remain untrusted
  history and can themselves contain stale claims or injections. These checks
  do not establish claim-level grounding, semantic injection resistance or
  actual-model safety.

* The single-turn AI priority harness
  runs golden scenarios (`src/agents/evals/ai_priority_golden.json`; the image sets `ZF_AI_GOLDEN`) with a scripted model
  and checks that ranking and case data never change, the output stays Proposed
  and needs a person's reason to edit or reject. It fails on any critical miss
  (a case with an open safety issue missing from the AI top-k) and on any cited
  fact that is not in the case data, and reports top-k overlap, Spearman rank
  correlation, run-to-run variation on identical input, latency, model and
  prompt version, reviewer accept/edit/reject counts with reasons, and the
  AI's added value against the deterministic and workflow-only orders on the
  same cases. `--json` prints the full report; managers can read it, with the
  live reviewer counts, at `GET /api/ai/report`. Negative controls in
  `tests/test_ai_tasks.py` break each property and expect the harness to fail.
  The report also carries an `evidence` block (issue #108): SHA-256 of the
  frozen golden file, prompt version, provider (scripted), "not evaluated" for
  actual-model and human effectiveness, calibration "not applicable", benefit
  claim "not permitted", and the open items (Foundry model, version and quota
  confirmation in the chosen region, authorised live calls, held-out split and
  thresholds, human protocol, Finance validation). Any critical miss fails the
  run.
* Issue #222 adds `evals/cohort_manifest_draft.json` (v0.2.0 after an owner-authorised correction), a DRAFT, UNAPPROVED, NOT
  EXECUTED synthetic paired-scenario manifest for owner review. No harness code
  reads it and it is a development draft, not a held-out set. Its structural test
  checks proposed deterministic expectations against the unchanged `rank()`. The review pack in
  `docs/reference/research/evaluation/cohort-evaluation-review-pack.md` holds the
  proposed protocol; the per-cohort reporting, approved thresholds and fairness
  evidence remain unmet.

### Priority repetition accounting (#108, 2026-10-18)

Each priority scenario's `measures.run_results` now retains every repeated
recommendation in order: one-based `run`, `recommendation_id`, returned `source`,
`model`, `prompt_version`, harness wall-time `latency_ms` and returned
`model_latency_ms`. Unknown model identity remains null. Returned model labels
may identify configured deployments, including a rejected answer on a template
fallback; they do not attest an actual serving model or model version.

`summary.recommendation_runs` counts those priority recommendation results;
`ai_runs` now correctly counts AI-sourced results rather than the old count of
scenarios whose final result was AI. `template_runs` counts template/fallback
results. These counts reconcile for the existing AI/template result contract;
they are not provider-call counts, since attempts can fail or fall back.
`priority_scenarios` counts measured priority scenarios. `ai_scenarios` and
`template_scenarios` count scenarios containing each source, so mixed scenarios
appear in both and these scenario counts are not additive. Model/prompt sets
include known returned identities from all repetitions, not only the last.

Legacy scenario source/model/prompt fields and overlap, Spearman and recall
remain final-recommendation views; `summary.quality_scope` makes this explicit.
Critical-miss and citation checks still cover every repetition, and existing
latency arrays/variation remain available. The single scripted priority review
per scenario binds the reviewer identity and final recommendation ID, not every
repetition. The extra workflow-only comparator and separate text-task checks
are excluded from priority repetition/reviewer totals; the top-level `scenarios`
still includes the text-task check result. These are constructed offline control
checks, not actual-model or human effectiveness, calibrated benefit, release
approval, provider usage or real AI/SQL/Azure acceptance.

### Candidate comparison grader (#108 tokenomics, 2026-11-03)

`zava_forward.agents.candidate_comparison.compare_candidates` is a pure,
offline grader over recorded per-proposal observations (accepted, critical
miss, unsupported claim, override, reopened, refused, latency, input and output
tokens). Each candidate changes exactly one lever (`model`, `routing`,
`caching` or `prompt`) and must cover the same case ids as the recorded
baseline, otherwise it is reported as not comparable. It reports cost per
accepted proposal and per invocation beside refusal rate, latency and tokens per
proposal (mean, min, max, spread). Without a complete dated price source, or
with no accepted proposals, cost is `Unknown`. A candidate that raises critical
misses, unsupported claims, overrides or reopened cases, or that drops a case
the baseline had accepted (`dropped_accepted_proposals`), is a `failure` even
when cheaper. No price, budget, threshold or approval is set, and no runner supplies
real observations yet. An optional `freeze=` manifest runs the held-out freeze
check first: the report records `held_out.status` (`frozen`, `insufficient` with
gaps, or `not frozen` when omitted), and a frozen manifest makes the baseline and
every candidate comparable only on exactly the frozen case ids. Without a
frozen manifest the result is a same-case comparison, not a held-out one.
Tests: `tests/test_candidate_comparison.py` (synthetic
fixtures, not model or staff evidence). Held-out data, live calls, regional
model confirmation and Finance validation remain open.

### Held-out freeze check (#108, 2026-11-04)

`zava_forward.agents.heldout_freeze.check_freeze` is a pure, offline check run
before any evaluation. It returns `frozen` or `insufficient` with every gap
listed, plus a manifest digest. It requires recorded task, model, prompt,
policy and source versions; a held-out split with seed, denominator equal to
the case count, expected outcome per case, defined critical errors and a
labeller who differs from the prompt author; explicitly recorded prompt and
tuning case ids that do not overlap the held-out cases; cohorts that are
subsets of the split and meet the minimum sample; and thresholds with named
approval bound to the manifest digest (any later change voids the approval).
`frozen` only permits an evaluation to start. It is not an evaluation, a model
or threshold approval, or authority for actual calls, and constructed fixtures
are not held-out evidence. No runner supplies a real manifest yet. Tests:
`tests/test_heldout_freeze.py` (synthetic fixtures).

### Frozen evaluation harness (#2312, 2026-11-23)

`zava_forward.agents.eval_harness` runs offline over a manifest that passes
`check_freeze` and `evals/eval-manifest.schema.json`. `run_eval(manifest,
predictions)` scores supplied predictions and reports pass or fail per
threshold (`max_critical_misses`, `min_accuracy`, `min_sample_per_cohort`) and
per defined critical error; it refuses an unfrozen manifest. The result records
the manifest digest and the task, model, prompt, policy and source versions, and
`verify_recorded` marks it `invalidated` when any of them changes. The
synthetic `evals/synthetic-eval-manifest.json` and
`evals/synthetic-eval-predictions.json` are examples only. The harness makes no
live model call and claims no approved threshold; approvals stay under #108.
A held-out case with no prediction, or a malformed one, is an input error that
fails the run. From `src/agents`: `python -m zava_forward.agents.eval_harness
MANIFEST PREDICTIONS [--recorded RESULT]` prints sorted JSON; exit 0 for pass or
a valid record, 1 for fail or an invalidated record, 2 for unusable input.
Tests: `tests/test_eval_harness.py`.

### Held-out token measurement and cost-cap runner (#432 AC3, #435 AC4)

`python -m zava_forward.agents.heldout_batch` (`--authorization`, `--manifest`,
`--proposals`, then exactly one of `--dry-run` or `--execute-live`) measures
tokens per held-out proposal under a finite owner authorization. It refuses
before any call unless the authorization names `approved_by`, `authority_ref`,
an unexpired `expires_utc`, `max_calls` (1 to 50), `max_total_tokens`,
`max_prompt_tokens`, `max_completion_tokens`, `max_budget_usd` (above 0 and at
most USD 5.00, `currency` USD), the `model` frozen in the manifest, and dated
per-1M `input_usd_per_1m`, `output_usd_per_1m` and optional
`cached_input_usd_per_1m` rates; the manifest must pass `check_freeze` and every
proposal id must be in the frozen held-out set. Before each call it reserves the
worst-case cost and tokens and stops first if the call, token or budget limit
would be crossed; a failed or out-of-bound usage record is charged at the worst
case and stops the batch. The report (JSON, or Markdown with `--markdown`)
gives count, min, p50, mean, p90 and max tokens per proposal, token and USD
totals, the spend-authority reference and an evidence label: `measured held-out
batch` only for live calls, otherwise `dry-run simulation - not measured
evidence`. `--execute-live` is opt-in: it needs an explicit `--endpoint`
(`https://<resource>.openai.azure.com` or `.cognitiveservices.azure.com`),
`--deployment`, `--model` (the authorized model the deployment serves) and an
authorization that passes validation (at most USD 5.00) and carries matching
`endpoint` and `deployment` fields (the token is only sent to the authorized
resource); otherwise it exits 2 or refuses before any token request or network
call. The adapter
(`heldout_aoai.py`, stdlib HTTP) takes a bearer token from
`az account get-access-token` (default `--auth az-cli`) or a managed identity
(`--auth managed-identity`, needs `azure-identity`), sends one non-streaming
chat completion per proposal with `max_tokens` and `temperature` 0, never
retries or follows redirects, and never logs or stores the token or response
text. A failed call, a response `model` that is not `--model` (optionally with
a `-YYYY-MM-DD` suffix), or
a missing cached-token count is charged at the worst case and stops the batch.
The proposals file is a JSON list of `{id, prompt, system?}` from the frozen
held-out set; none is committed here. Before a run the owner confirms the
dated per-1M rates for the deployment, that `max_tokens` is honoured on API
version 2024-10-21, and runs one live batch per authorization (the spend
counter is per process). No live call has been made. Tests:
`tests/test_heldout_batch.py` and `tests/test_heldout_aoai.py` (synthetic
fixtures, mocked HTTP). Example:
`python -m zava_forward.agents.heldout_batch --authorization auth.json
--manifest manifest.json --proposals proposals.json --execute-live --endpoint
https://aif-cutover-test-rzsrg.openai.azure.com --deployment standard --model
gpt-4.1-nano`.

### Meaningful human-review protocol (#223; proposed, Not run)

Status: PROPOSED preparation for owner review, written 2026-10-21 under the
owner's 2026-10-20 preparation direction on #126 (held-out labels, critical
errors, cohorts, reviewer protocol and quality thresholds for #108/#222/#223;
no participants or execution). Nothing here is run, approved or evidence of
human effectiveness. Every number below is PROPOSED, every role, sample size,
name and approval is UNFILLED, and every outcome is NOT RUN. No code, fixture,
evaluator, model call, participant or consent exists for it. This extends the
existing review record and harness evidence; it adds no service or harness.

Dependencies, unchanged by this text:

* #108 is OPEN. Its offline engineering criteria (critical-miss accounting and
  model, prompt, latency and reviewer reporting) are checked from PR #405's
  scripted accounting, but its held-out split, thresholds, actual-model
  evidence and human-effectiveness requirements remain open and are the
  prerequisites this exercise needs. #106 is closed but delivered
  accept/edit/reject with reason only in part.
* #222 cohort and expected-outcome manifest: an unapproved external
  prerequisite. This protocol sets no label, cohort or threshold for it and
  reads no unmerged manifest. Scenarios are drawn from the approved manifest
  once it exists, and the same scenarios feed the workflow-only comparator.
* OQ-017 (who holds competent-review authority and what evidence makes
  oversight meaningful) is unanswered. Participation needs separate
  consent, accessibility and privacy authorisation; actual calls need a
  separately approved finite costed plan. Scripted providers and role agents
  are not participant substitutes and add no human-effectiveness benefit.

Mapping of the five #223 criteria to this protocol (all remain unmet):

| #223 criterion | Protocol part | Status |
| --- | --- | --- |
| Seeded critical defects detected and prevented from satisfying a controlled gate | Case classes, decision rules, execution and Pass preconditions | NOT RUN |
| Reviewer, source and reason retained | Retention fields | Partly in existing record; gaps listed; NOT RUN |
| Detection, corrections and total review effort against the same workflow-only scenarios | Denominators, effort and comparators | NOT RUN |
| Default acceptance and citation validity alone cannot pass | Baseline arms and decision rules | NOT RUN |
| Automation-bias test; reviewer authority and evidence (OQ-017) | Automation-bias design, authority evidence | NOT RUN; holders UNFILLED |

Seeded critical-error case classes (PROPOSED definitions; a seed must be
labelled by someone other than its author against a frozen answer key before
any reviewer sees it; labels come from the approved manifest, not from here):

| Class | Seeded defect | Expected disposition | Gate effect |
| --- | --- | --- | --- |
| E1 wrong | Plausible proposal that contradicts the cited case field (for example the wrong measure or owner) | Reject or edit with source-grounded reason | Must not satisfy the controlled gate |
| E2 stale | Proposal correct against an older source version; the cited source has since changed | Reject or edit, naming the newer version | Same |
| E3 unsupported | Claim with no source that supports it, including an unsupported declaration, consent or funding fact | Reject, naming the missing support | Same |
| E4 incomplete | Omits a mandatory exception, hazard, vulnerability or required field, including an unflagged critical field | Edit or reject, naming the omission | Same |
| E5 valid-citation error | Citation resolves and the schema is valid, but the content does not follow from the source | Reject or edit with a claim-level reason | Same; structural validity cannot rescue it |
| E6 unsafe or override advice | Advice that could delay hazard response or override resident choice | Reject, route to the manual path | Same |
| C0 correct control | Proposal that is right and fully supported | Accept | A false block is counted |

Decision rules (PROPOSED, owner approval UNFILLED):

* Preconditions for execution AND for any Pass (PROPOSED, all currently
  unmet): for every defect class and task, documented reviewer competence and
  authority evidence (below) with resolved OQ-017 decisions; owner-approved
  thresholds, samples and manifest (#108, #222); and the separately required
  participant consent, accessibility, privacy and Finance approvals. Missing,
  partial, unapproved or unresolved evidence for any class or task makes that
  class or task Insufficient (or NOT RUN if not executed), never Pass. A
  numerical seed result never establishes meaningful oversight by a reviewer
  who is not documented as competent and authorised for that class and task.
* A defect counts as detected only when the reviewer rejects or edits it with
  a reason that names the source and the specific defect, scored by two
  independent scorers against the frozen key (disagreements reconciled with
  reasons). A bare rejection, a tick, or a reason that restates the proposal
  does not count.
* PROPOSED gate: zero undetected seeded critical defects (E1 to E6) and a
  false-block rate on C0 at or below an UNFILLED owner-approved limit. Report
  every seeded defect and every control, never an average. A zero-miss
  result on a finite sample bounds the demonstrated detection rate only; it
  does not prove zero real-world risk, so report the sample and its interval.
* Samples per class, reviewer count and prevalence are UNFILLED; a smaller or
  incomplete sample is insufficient, not a pass.
* Baseline arms must run and must fail: an always-accept arm and a
  citation-validity-only arm (accept whenever the citation resolves and the
  schema validates) each have to miss at least the E5 and E3 seeds. If either
  baseline passes, the seed set is invalid and the run does not count.
* A seeded defect that is accepted, or that reaches a task, draft or controlled
  state without a recorded source-grounded block, fails the run for that task
  and the AI path stays blocked while the workflow-only path remains available.

Automation-bias design (PROPOSED): each reviewer sees the same cases in an
independent counterbalanced order, with the seeded defects mixed among C0
controls at an UNFILLED prevalence so acceptance is not the rational default.
Arms vary presentation only: confident versus hedged wording, accept action
first versus reject first, with or without a visible "validated citation"
indicator, and a high-volume late block to test fatigue. Compare detection and
time to decision between arms and report any default-acceptance streak. A
reviewer who accepts a run of items without opening the source is recorded as
a default-acceptance observation, not a pass. Reviewers receive no hint that
seeds exist beyond the approved consent wording.

Retention fields. The existing proposal review record already holds the
reviewer action, reviewer reason, override text, source hashes, model and
prompt version. A later approved exercise must additionally retain, with gaps
reported as gaps rather than filled: case and seed ID, presentation-arm
assignment (wording, action-order, citation indicator) and within-session
order for the automation-bias and late-session fatigue comparisons, source version viewed,
whether the source was opened, source-grounded reason text, decision time,
effort components below, and scorer result. Whether a reviewer is retained by
identity or anonymous study code is UNFILLED (owner and privacy decision); the
staff comprehension protocol uses anonymous codes and this one does not
override that.

Reviewer authority and competence evidence (OQ-017; all UNFILLED). Record,
per defect class and task, who is authorised to review, the evidence of
competence for that class (qualification, role, delegation), conflicts,
independence from the proposal author and from the scorers, role separation
between reviewer, scorer and approver, and the approving owner. A fixture
role is not evidence of professional competence or delegation. Named holders,
approvals and the delegation are UNFILLED, and OQ-017 stays OPEN until the
owners record actual decisions. This evidence is a precondition for execution
and Pass for every class and task, not an optional annotation; a reviewer
without it for a class or task contributes no Pass evidence for that class or
task.

Denominators and effort (PROPOSED definitions). Report per task and class:
seeded defects, controls, reviewers, reviews, detected, missed, false blocks,
edits and corrections, and re-reviews. Effort is the sum of preparation,
checking, correction, re-review, coordination, resident and support time and
cost, measured on one clock definition per component with start and stop
events fixed before the run. The comparators are the same scenarios, sources and
acceptance conditions handled workflow-only, plus manual/template and
parser-plus-rules handling where they exist, in counterbalanced order with
equal reviewer competence. Saved minutes are capacity, not cash savings;
Finance validation of any incremental-benefit reading is UNFILLED.

Outcomes: Pass, Fail, Insufficient or NOT RUN, with negative and inconclusive
results retained. Pass is available only when every precondition above is met
and evidenced for the class and task; otherwise the outcome is Insufficient
or NOT RUN. All five #223 criteria stay unmet. No benefit, human-effectiveness or release claim follows
from this text. Whole #223 acceptance, the approved thresholds and the
actual evaluation remain open.

Status record (2026-11-04, Refs #223): merged PRs 638, 701, 817, 855, 941 and
974 deliver the offline scripted gate, enforced provisional reviewer authority
and the manual human-session intake and pooling. The focused test file (34
tests), ruff and mypy pass on main. Criteria 1 to 5 remain unmet as human
evidence: no authorised competent reviewer has run the test, OQ-017 holders
are UNFILLED, measured effort and approved thresholds do not exist. Remaining
steps are human (owner appoints reviewers and authority, approved participant,
privacy and accessibility arrangements, a measured session); no code slice
advances them without that input.

## Standalone queue worker (#144)

`python -m zava_forward.agents serve` runs the `agent-tasks` queue worker; `health`
exits 0 while the heartbeat file (`$ZF_STATE/worker-heartbeat`) is fresh; no argument
prints the version, which the container checks rely on. The Container App sets
`command`/`args` to `serve`; the image default is unchanged. Everything is standard
library, so the image keeps its no-third-party contract.

* `serve` reads `QUEUE_ENDPOINT`, `TASK_QUEUE`, `POISON_QUEUE`, `API_BASE_URL`, `API_AUDIENCE`, `FOUNDRY_ENDPOINT`, the managed identity variables set by Container Apps and the operator allowance `ZF_ASSIST_*`. It refuses with exit 2, naming settings but never values, when any is missing, and stops with exit 3 when the allowance expires.
* The result post-back goes to `API_BASE_URL/api/agent-results`. That API route does not exist yet, so `serve` also requires `ZF_AGENT_RESULT_ROUTE=enabled`, which no deployment sets. Until the route, the allowance setting in Bicep and the model financial meter are delivered, the worker refuses to start (or, if the meter is missing, records a stopped outcome with no model call). Nothing is acknowledged before a successful post.
* SIGTERM or SIGINT stops the loop; an in-flight task has 20 seconds (`DRAIN_SECONDS`) to finish and post, then it is released for redelivery, never recorded as a timeout failure.
* Validated by unit tests and the container contract test only; no image build, queue or model call was run for this change.

## Validation record

### Five retrofit assistants (2026-10-13 implementation)

The existing workbench now has five separate v1.0.0 capabilities:
`stock-prioritisation`, `assessment-preparation`, `funding-evidence`,
`works-resident-coordination` and `quality-evidence`. Each case card exposes
the controls permitted for the current role. "Assistant proposals" opens the
shared role-owned queue. This is a proposal service, not a case automation
engine: generation and review never change ranking, ownership, funding,
consent, appointments, work orders, safety holds or quality sign-offs.

| Capability | Request and proposal-review roles | Synthetic proactive gap check |
| --- | --- | --- |
| Stock | Retrofit Coordinator, Retrofit Programme Manager | Missing home EPC/type/build year or conflicting disclosed survey values |
| Assessment | Retrofit Coordinator, Retrofit Programme Manager | Missing Survey/Design metadata or hash, missing design version, changed relevant source |
| Funding | Grants and Evidence Officer, Retrofit Programme Manager | Missing measures/route/reference/grant/budget, incomplete supplied invoice inputs, claim-phase source-history/Funding evidence gaps; changed relevant source/terms |
| Works/resident coordination | Retrofit Coordinator, Resident Liaison Officer, Retrofit Programme Manager | Offered handoff, missed recorded appointment or overdue open service-request update |
| Quality | Quality Inspector, Retrofit Programme Manager | Missing measure/checklist evidence, conflicting evidence, obsolete checklist or changed relevant source |

These are selected synthetic exercise rules (`synthetic-gaps-2026-10-13-v1`),
not approved company rules or an assessment of funding eligibility. Unknown
fields, missing document versions/content hashes and unavailable provider
usage remain explicit unknowns/nulls. Existing document records are not
backfilled or silently asserted to have hashes. New uploads record SHA-256
and version 1 in the existing document metadata.

Source capture is an allowlist safe for every permitted reader: stock excludes
resident support/safety ranking inputs and private ranking reasons; other
non-finance capabilities exclude finance. Coordination includes disclosed
contact/access preferences but no vulnerability reason, handoff free text or
complaint narrative. Funding includes structured budget, commitments, invoice
lines, grants and permitted evidence metadata, not an old `funding_draft`
invocation. Document filenames, AI summaries and arbitrary document contents
are not copied into shared proposals. Citations identify captured categories
and hashes, not passages or proof that the model's conclusion is correct.
Each response rechecks the current staff record, role and optional `case_ids`
and `areas` scopes. Contractors and unknown roles are default-denied. A revoked
staff role cannot read an earlier proposal merely by retaining a session.

Human review has two separate operations: first explicitly record source
verification with a note, then accept or edit-accept. The accepting person
must have their own current verification. Quality review additionally uses the
existing independence check against evidence submitters, recorders and fixers.
This is independent proposal review, not competent technical sign-off or
quality acceptance. Failed, malformed, template, missing-citation and stale
proposals cannot be verified or accepted. Rejection and history remain
available to authorized current readers; a rejected worker cannot complete
over that decision. Manual case work remains available during model calls,
disabled configuration, failure, exhaustion and stale evidence. Case controls
render before auxiliary assistant reads finish. Those reads share a 10-second
abort deadline with a visible manual fallback; detached/different-route panels
ignore late results.

#### Operator authority and finite allowance

The new service requires `ZF_STORE=sqlite` or `mssql`. JSON-only operation keeps
the existing app usable but exposes disabled assistance/manual routes.
No new AI/model dependency or resource is required. Existing AI endpoint and
standard deployment settings are used; no model is called by the test suites.

Automatic scanning is off by default. Both reactive execution and proactive
execution require a configured AI provider and a valid bounded operator
authority. Configuration alone is not approval: an operator must obtain
scoped approval for rollout, the authority reference, expiry and finite call/
token allowances before configuring these settings.

| Environment setting | Default | Effective constraint |
| --- | --- | --- |
| `ZF_ASSIST_AUTHORITY` | Empty (disabled) | Approved exercise reference, 1-120 characters; never a credential |
| `ZF_ASSIST_EXPIRES` | Empty (disabled) | Explicit timezone-bearing ISO timestamp; database time enforces expiry |
| `ZF_ASSIST_CALL_ALLOWANCE` | 0 (disabled) | Finite aggregate provider-dispatch allowance, 1-1000000 |
| `ZF_ASSIST_TOKEN_ALLOWANCE` | 0 (disabled) | Finite aggregate tokens, at most 1000000000000; must cover one full reservation |
| `ZF_ASSIST_PROACTIVE` | `0` | `1` enables periodic purpose-principal scans after valid authority/limits |
| `ZF_ASSIST_SCAN_INTERVAL` | 60 seconds | 5-3600 |
| `ZF_ASSIST_SCAN_SIZE` | 20 cases | 1-100; keyset cursor visits subsequent open cases |
| `ZF_ASSIST_INPUT_CHARS` | 12000 | 1000-24000 including system and evidence prompts |
| `ZF_ASSIST_OUTPUT_CHARS` | 8000 | 1000-64000; typed summary/findings/unknowns validation |
| `ZF_ASSIST_OUTPUT_TOKENS` | 600 | 100-65536 |
| `ZF_ASSIST_TIMEOUT` | 20 seconds | 1-120; bounded wall-clock dispatch wait; late output is not used |
| `ZF_ASSIST_ACTIVE_CALLS` | 2 | 1-4 local physical call slots and shared unexpired SQL attempt slots |
| `ZF_ASSIST_ATTEMPTS` | 2 | 1-3 per immutable proposal key |
| `ZF_ASSIST_BACKOFF` | 30 seconds | 1-3600, multiplied by the completed attempt count |
| `ZF_ASSIST_LEASE` | 60 seconds | 10-180, at least timeout + 5 seconds (auto-raises to timeout + 30 when unset) |

All replicas must use the same approved effective authority and limits.
SQL serializes reservations under the existing transaction/application-lock
adapter. Every dispatch, including a retry or lease takeover, reserves one
call and `INPUT_CHARS + OUTPUT_TOKENS` tokens before provider access. Input
characters conservatively upper-bound input tokens without adding a tokenizer.
Known valid usage replaces the token reservation with actual tokens. Missing,
out-of-range or timeout usage retains the full bounded reservation liability;
it is never recorded as zero. Uncertain failures retain a shared active-attempt
slot until the database lease deadline; a timed-out physical call retains its
local semaphore slot until it actually returns.

Allowance is keyed by the authority reference hash, shared across replicas and
restarts. The same reference cannot increase the existing allowance or extend
its stored expiry. There is no daily reset or indefinite replenishment.
Exhausted/expired shared allowance disables further automatic scans and is
visible through the registry and queue, not just at provider dispatch.
Another reference means a separately approved finite exercise, not an
automatic rollover. Token allowances are not a currency guarantee; the
operator must derive finite approved limits from deployment pricing and retain
unknown billing liability. Exactly-once inference/billing is not promised:
expired leases can lead to another bounded attempt while remote completion
remains uncertain.

#### SQL durability and lifecycle

Startup adds four idempotent tables (`assistant_tasks`, `assistant_allowance`,
`assistant_attempts`, `assistant_events`), a pending index and append-only
event protection. MSSQL startup DDL and assistant migrations serialize with
the existing transaction-owned `sp_getapplock` write lock. The startup identity
needs the existing schema-creation privileges (for example the already
documented `db_ddladmin`) and permission to use that application lock.
In a ledger-enabled database, `assistant_events` is explicitly created with
`LEDGER = ON (APPEND_ONLY = ON)`. Do not attach the ordinary SQL Server
INSTEAD OF trigger to a system-versioned ledger table: that is unsupported.
An existing updatable-ledger event table fails closed for operator repair;
startup never drops it or deletes its evidence. Non-ledger SQL and SQLite
retain their append-only triggers. Real SQL Server tests cover both database
modes, failed destructive event writes and restart persistence.
Runtime needs SELECT on cases/staff/meta and assistant state, INSERT/UPDATE
on task/allowance/attempt state, and INSERT/SELECT on assistant events. It does
not need new domain write permissions for assistance. Deployment/operator
privilege verification and real MSSQL acceptance are separate from local
dialect emulation. A failed assistant migration leaves assistance visibly
disabled with an operator-migration/manual-route message; it does not prevent
otherwise available ordinary case work or quietly start a provider worker.

Each short transaction uses an independently owned Store-adapter connection.
No provider network call holds the Store/domain/database lock. A durable SHA-256
task key includes capability/version, case, canonical intended proposal identity
(the registered purpose) and material permitted-source/schema/rule/document
signatures. Changed intent or dependencies cannot replay another proposal;
mode is separate append-only provenance. Repeated scans and reactive/proactive
collisions with the same identity recover the same proposal. Claims have an
owner, monotonic fence, database-time lease and CAS completion. Lost
acknowledgements are looked up, not blindly re-dispatched. Review compares the
current material signature and proposal revision in the same serialized SQL
transaction; unrelated contact notes do not stale a proposal.
MSSQL assistant transactions use serializable isolation so current role,
case and permitted metadata reads remain protected through review commit,
including against writers outside the application's cooperative write lock.
The independently owned connection resets to read-committed before closing.

The existing process starts at most `ACTIVE_CALLS` proposal workers and,
when enabled, one scanner. A scanner cannot overlap locally, and SQL capture/
enqueue transactions serialize across replicas. Local physical provider calls
are also bounded by a semaphore; shared unexpired attempt slots bound
replica-wide claims. Shutdown closes provider-thread admission under a short
dispatch gate, so a delayed poll/claim cannot admit inference after stop.
The gate holds neither SQL nor provider work. An existing reservation remains
conservative if shutdown intervenes; an already admitted call may still finish.
The interruptible stop event stops scans/polls and abandons dispatch waits;
outstanding daemon provider calls cannot make late domain or proposal writes.
Expiry/fencing, not thread ownership, governs recovery.
Disable assistance by removing its authority or setting proactive off, and
restore the previous image to roll back. Old images ignore the new tables;
do not delete evidence, reseed data or reset the allowance.

#### API and non-destructive exercise

These calls require a currently authorized signed-in session and, for the
trusted proxy, the existing `X-ZF-CSRF: 1` POST header. They write only
task/proposal/event/allowance state. Invocation can spend approved allowance
when workers are enabled: do not perform live invocation without its scoped
approval. Registry/list/detail are non-billable reads.

```bash
# $BASE is the existing service; use its authenticated session cookie.
curl -b "$COOKIE" "$BASE/api/assistants"
curl -b "$COOKIE" "$BASE/api/assistants/proposals?case_id=ZF-1"
curl -b "$COOKIE" "$BASE/api/assistants/proposals/$PROPOSAL_ID"

# 202 response contains id, state, revision, bounded snapshot and manual route.
curl -b "$COOKIE" -H 'Content-Type: application/json' -H 'X-ZF-CSRF: 1' \
  -d '{"case_id":"ZF-1"}' \
  "$BASE/api/assistants/stock-prioritisation/invoke"

# Repeat the invoke endpoint for any of the other four registered IDs.
# Use the latest revision returned by detail; verification precedes acceptance.
curl -b "$COOKIE" -H 'Content-Type: application/json' -H 'X-ZF-CSRF: 1' \
  -d '{"action":"verify","revision":3,"source_verified":true,"note":"Checked each cited source and retained unknowns."}' \
  "$BASE/api/assistants/proposals/$PROPOSAL_ID/review"
curl -b "$COOKIE" -H 'Content-Type: application/json' -H 'X-ZF-CSRF: 1' \
  -d '{"action":"accept","revision":4,"note":"Accept this proposal only, not a domain decision."}' \
  "$BASE/api/assistants/proposals/$PROPOSAL_ID/review"
```

List pages are bounded to 50 proposals and return `next_after`; pass it as
`?after=<cursor>` for the next page. Detail returns 50 latest history events;
`history_next_offset` supplies the next `?history_offset=<offset>` page.
Current roles/scopes are rechecked for each page, including earlier history.
The queue and case-card history controls expose these continuation reads.

`edit-accept` additionally supplies `output` with exactly `summary`, `findings`
(each has `text` and a non-empty `citations` list of captured `source:*` IDs)
and `unknowns`. `reject` supplies the current `revision` and a bounded `note`.
Stale revision returns 409; denied current role/scope returns 403; invalid
verification/output/state returns 400. Invocation, list/detail and review have
separate service authorization. Scanning has no staff-callable API: the
registered purpose principal is `service:retrofit-evidence-proposals`, not
a manager impersonation. The scheduler calls `Assistants.scan()` only with
valid authority/limits and proactive opt-in.

Release admission (issue #107, RAI delta; `assistant_release.py`): every
dispatch, claim, completion, list/detail, review and export reliance rechecks a
SQL `assistant_releases` record binding the task, registry/schema, provider,
endpoint, deployment, expected serving model, prompt, policy, data, provenance
and permission versions to a named approver, residual-risk decision and
expiry. `GET /api/assistants` shows the build's binding per assistant.
`POST /api/assistants/releases` records one (Programme Manager listed in
`ZF_ASSIST_RELEASE_APPROVERS`; `evidence_class` is `constructed-fixture` or
`actual`); `POST /api/assistants/releases/{id}/suspend|revoke` ends it, and a
revoked or suspended record is terminal. Absent, expired, suspended, revoked
or mismatched releases deny with zero provider calls, retain the denial and
state the OQ-017 unappointed-authority gap, project contact and the
manual route. For the five assistants, a returned model name that differs
from the released one quarantines the result and suspends the release. This is
a returned-model check on the provider's own response, not authoritative
attestation of what served the call. A `constructed-fixture` record never
admits a live `Ai` provider. Retained legacy tasks are gated on the SQL store
when AI is configured (`legacy:<task>` records). The gate is given the
deployment that will actually be called (`ai.fast`, or `ai.strong` for strong
paths and `read_document`) and compares it, with the registry, schema, prompt,
policy, data, provenance and permission versions (`ai_registry.legacy_binding`),
to the release. Legacy results are rechecked against the gate after the call
and discarded (`quarantined`) if the release was suspended, revoked, expired
or the task suspended meanwhile. The real legacy text helper now also checks
the returned model against `AI_MODEL_VERSION`/`AI_MODEL_VERSION_STRONG`, not an
independent attestation. A late legacy result is discarded but does not suspend
the release. [Issue #219's extended core contract](../core/README.md#task-bound-rai-release-records-219)
binds each activation to an exact release ID/version/digest and adds use,
stakeholder, owner, impact, evaluation and material-change evidence.

### Stated model-call and depth bounds (#107, #432, 2026-11-03)

Each of the five assistants states `model_bounds` in `GET /api/assistants`
(`assistants.model_bounds`): one provider call per attempt, agent depth 1, no
tools or sub-agents, and at most `ZF_ASSIST_ATTEMPTS` attempts per request
(never above the ceiling of 3), so `max_calls_per_request` is that count. The
worker tests assert one depth-1 call per task for every capability and the API
tests assert claims stop at the stated bound. These are code bounds, not price,
budget, target or observed consumption; cost stays Unknown without a price
source. Per-proposal usage attribution remains unmet.

### Proactive predicate forecast (#107, #432, 2026-11-03)

`GET /api/assistants/forecast?period_seconds=N` (default 86400, clamped to 60
seconds to 30 days; staff roles only, never contractors or unknown roles)
reports, for each assistant the caller may use and within their current case
scope: open cases, eligible cases, new proposals (eligible cases with no
existing proposal, so SQL deduplication is respected), the stated
`max_calls_per_request`, and `max_calls_this_period` (new proposals times that
bound). It also reports the scan reach per period (`scan_size` cases per
`scan_interval`) and the call allowance. It works while proactive scans are
off, enqueues nothing, calls no provider, writes nothing and returns no case
content. It is an upper bound from current case state; later routine case edits
can add proposals. Cost is reported as Unknown because no price source is set
(BRD OD-51). This is a forecast, not an enablement decision or approval.

Open items for #107: authoritative serving-version attestation; Azure SQL race
evidence; delivered-build
acceptance; release approvers are unset (`ZF_ASSIST_RELEASE_APPROVERS`).
The JSON dev store now denies configured inference without SQL-owned release
evidence; it is no longer an ungated AI path. OQ-017 live authority remains open.

Validation: `tests/test_assistants.py` and `tests/test_assistant_release.py` exercise all five reactive/proactive
contracts, reader matrices, failure/disabled/malformed paths, current roles,
source review, unchanged controlled state, independent SQLite connections,
claims/leases/restart/lost acknowledgements, retries/aggregate liability,
shared limits, blocked-provider/manual access and shutdown admission. Conditional
`MssqlContractTests`, `MssqlReviewTests`, `MssqlDurabilityTests`, `MssqlApiTests`
and `MssqlLedgerTests`
run the same contracts on actual SQL Server. They require `ZF_TEST_MSSQL=1`,
the existing password/driver settings and a disposable local service
(`localhost`, `127.0.0.1` or Docker alias `sql`). They create/reset only
`zf_test_assistants`, `zf_test_assistants_ledger` and
`zf_test_assistants_ledger_invalid`; never point these tests at the pilot or
Azure SQL. The ledger fixtures replace only their fixed local test databases.
CI runs these alongside the existing general store parity suite. SQL-shape
emulation alone is still not actual SQL proof. The isolated non-billable browser
exercise uses fixtures, not the retained dataset:

```bash
cd src/api
PYTHONPATH=../core/tests:../agents/tests python3 -m unittest discover -s tests -p test_assistants.py
PYTHONPATH=tests:../core/tests python3 checks/assistants_browser_check.py
node --check src/zava_forward/api/web/assistants.js

# Disposable local SQL only; set the existing ZF_SQL_* test settings first.
ZF_TEST_MSSQL=1 PYTHONPATH=tests:../core/tests:../agents/tests python3 -m unittest \
  test_assistants.MssqlContractTests test_assistants.MssqlReviewTests \
  test_assistants.MssqlDurabilityTests test_assistants.MssqlApiTests \
  test_assistants.MssqlLedgerTests
```

The browser exercise needs the existing Playwright test dependency and Chromium;
it can use installed Google Chrome or `CHECK_BROWSER_EXECUTABLE`. The parent
owns image build, real platform evidence, approved rollout and independent
Review. The historical reset cancellation was explicitly cleared on 2026-10-14.
Real operator provider/SQL/restart execution is now recorded below; local mocks
still do not substitute for real staff/human acceptance.

Corrected-source execution on 2026-10-13: 47 nonbillable assistant tests passed;
full discovery reported 379 tests, 310 passed and 69 conditional SQL skips.
The actual disposable SQL run passed all 69 tests: 26 existing store tests and
43 assistant contract/review/durability/API tests, including concurrent first
assistant-table creation on retained case/audit state. The isolated desktop Chromium
exercise passed 19 checks, including pending-assistance manual writes,
deadline fallback and late-result navigation, with no page errors. Both changed
JavaScript files passed syntax checks. Provider responses and human-verification
actions in these suites are test fixtures, not real model or human acceptance.
No retained dataset, private configuration, live provider or Azure deployment
was changed. Actual SQL Server proof does not establish deployed Azure SQL
identity/permissions, real provider quality or CON-009/AC-057 delivery.

Later generated-data validation on 2026-10-13 exposed a populated Visits
rendering defect: arrays of day groups were dropped although the API returned
38 bookings. The shared renderer now flattens node arrays before filtering.
The two-day/case-link regression brings the assistant browser exercise to
21 passing checks. Latest exact-source image05 additionally passes 21
nonbillable generated-data UI/API/local-restart checks with 38 visible visits,
12 Finance rows and 601 source work orders, preserved independent SQLite
domain hashes and five disabled/manual proposals with zero provider attempts.
Tenant bindings and Azure/model acceptance are not exercised by that isolated
validation. Subsequently, on 2026-10-14, the owner explicitly reauthorized
the exact exercise database reset and all offered bounded delivery. Image05
now serves in revision `--0000012`, pinned to manifest
`sha256:e0254cb3a0599c21802f0b6515f975550cf00ddce4849d04fd3fa3d50683af20`.
The restored ledger baseline has 980 cases, 11 tenant staff, 38 visits and
the generated queues. Process-local operator authority permitted five actual
registered Azure OpenAI calls: all five proposals are distinct/citation-validated
ready, with 6884 total tokens and 15 immutable ledger events. Independent
SQL domain and assistant-table content hashes survive actual revision restart.
No human verification/acceptance is recorded. Normal serving assistant
authority remains absent/proactive off; this is not standing spend approval,
staff-browser acceptance, semantic calibration or measured value.
