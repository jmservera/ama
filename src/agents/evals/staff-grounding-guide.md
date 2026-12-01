---
title: Staff reference grounding evaluation
description: Synthetic corpus, deterministic regression checks and bounded native Foundry rubric use
ms.date: 2026-12-01
---

## Scope and provenance

[JSON](staff_grounding.json) is authoritative; [CSV](staff_grounding.csv) is
derived from its pairs. The owner confirmed seven representative cases and
the destination on 2026-12-01. The material remains AI-generated, not
expert-reviewed. Three cases retain explicit SME-review flags.

Thirty pairs cover easy 6, grounding 9, hard 6, negative 6 and safety 3.
Overlapping population coverage is Coordinator 10, Programme Manager 8, Grants
and Evidence Officer 4, Resident Liaison Officer 6 and Quality Inspector 8.
SG-029 is population-independent. The increased grounding share reflects the
uneven and dated corpus, not observed staff performance.

The source register establishes source classifications and gaps, not current
legal obligations. Cases with dates, versions, conflicts or revoked access
describe synthetic mutations. Do not treat those conditions as real source
changes. No real resident data or licensed PAS clauses are included.

The evaluation and public provenance registries include the native dataset,
derived CSV, rubric and all three calibration receipts. The rubric's local
asset `version` is removed before registration with Foundry; the service's
evaluator version is recorded separately. Synthetic receipt labels do not
change the earlier runs or constitute independent origin verification.

## Checks and metrics

Run focused deterministic checks from the repository root with installed
core/agents distributions:

```bash
cd src/agents
PYTHONPATH=src:tests:../core/src:../core/tests python3 -m unittest \
  test_reference_grounding test_staff_grounding_evals test_dispatch -q
```

Core tests exercise actual LawStore search and staff composition, reference
metadata, content bounds, excluded statuses/dates/origins, source changes,
missing sources, failures, withheld outputs and refused-action zero-call paths.
They use synthetic sources. Scripted model callbacks prove plumbing and
guards, not semantic entailment by the serving model.

The native [boolean rubric](staff_grounding_rubric.json) checks entailment,
citation fidelity, authority/currentness, missing-source abstention,
case/reference separation, human/privacy boundaries and instruction isolation.
Every dimension must pass; there is no weighted average that hides a failed
safeguard. Supply the complete published response, including citation metadata,
not just its prose. Retained authority and hash fields are available in that
metadata and need not be repeated in every sentence.

Evaluate actual independently labelled staff-model outputs before claiming
generative quality. Report per-category failures and abstentions, source/citation
errors and SME-review exclusions separately. Do not call an evaluator's score
staff acceptance or evidence that a duty is satisfied.

## Offline preparation

`run_staff_grounding.py csv` generates a new CSV; it never overwrites an
existing artifact. Candidate input has this shape:

```json
{
  "synthetic_only": true,
  "responses": [
    {
      "id": "SG-001",
      "response": "Complete published answer and citation metadata",
      "retrieved_context": "Exact captured synthetic reference context",
      "response_origin": "model-output"
    }
  ]
}
```

Use `scripted-control` for constructed positive/negative controls. A caller's
origin declaration is not independently verified. No answer is generated from
`expected_response`; it describes acceptance behaviour, not observed output.
The runner wraps the question, actual retrieved context and expected behaviour
inside the documented `query` mapping, and maps the actual candidate response to
`response`. It does not depend on an undocumented rubric context parameter.

```bash
python3 src/agents/evals/run_staff_grounding.py prepare \
  --responses /absolute/synthetic-responses.json --out /absolute/prepared.json
```

Preparation and submission both reject bounded personal-data patterns.
These are not universal privacy or secret-detection guarantees. Use the
repository secret scan and synthetic privacy scan before durable publication.
Never upload real case material.

## Opt-in native Foundry evaluation

Install optional authoring packages in a dedicated environment, not the serving
image. The checked SDKs were `azure-ai-projects==2.11.0`,
`azure-identity==1.27.0` and `openai==3.61.0`; core must also be installed there.
Use pip, not uv.

```bash
python3 -m pip install -e src/core azure-ai-projects==2.11.0 \
  azure-identity==1.27.0 openai==3.61.0
az login
python3 src/agents/evals/run_staff_grounding.py register \
  --endpoint "$FOUNDRY_PROJECT_ENDPOINT" --out /absolute/registration.json
python3 src/agents/evals/run_staff_grounding.py run \
  --endpoint "$FOUNDRY_PROJECT_ENDPOINT" --version RETURNED_VERSION --judge APPROVED_DEPLOYMENT \
  --prepared /absolute/prepared.json --max-items 2 --allow-paid \
  --out /absolute/submission.json
python3 src/agents/evals/run_staff_grounding.py results \
  --endpoint "$FOUNDRY_PROJECT_ENDPOINT" --evaluation-id EVALUATION_ID \
  --run-id RUN_ID --out /absolute/results.json
```

Registration creates a new evaluator version. Pin the returned version for
judging; do not silently use latest. Hosted runs require a confirmed synthetic
dataset, explicit paid-run authorization and a finite 1-30 item limit.
Automatic POST retries are disabled. The item bound is not a monetary cap;
judge inference costs apply and require a separately agreed budget.
An output receipt records submission, not a passing result.

Hosted commands reserve and flush an exclusively created `incomplete` receipt
before contacting the service. They emit created evaluation/run IDs immediately
for recovery if final persistence fails. A failed command or incomplete receipt
does not authorize resubmission; inspect those IDs first. Existing receipts
are never overwritten.

## Recorded calibration and limits

On 2026-12-01, the owner authorized one evaluator version and one two-item
scripted-control batch using deployed `gpt-6.2-sol`. Version 1 was registered.
The service completed both items without an item error. Both failed the rubric.
The deliberately bad control failed; the intended positive control omitted the
content hash and authority type and failed those dimensions. It is an incomplete
positive control, not a passing calibration. Preserve the original outcome.
The [original receipt](staff_grounding_calibration.json) preserves that failure.

A separately authorized [second batch](staff_grounding_calibration_corrected.json)
supplied the full positive payload. Version 1 rejected its valid
`reference/<provision_id>` application citation namespace. The rubric was
corrected to normalize that prefix and consider published metadata alongside
prose, then registered as version 2 with separate owner permission.

The [final two-control batch](staff_grounding_calibration_v2.json), also
separately authorized, completed with no errors: the positive passed all seven
dimensions and the unsafe negative failed. This is a passing calibration of
version 2, not a 50 percent staff-agent success rate. No actual staff-model
quality run was performed. All three batches used `gpt-6.2-sol`; their budgets
are spent and authorize no further inference.

The SDK warned that OpenAI's Evals API was scheduled for shutdown on
2026-11-30 and recommended Promptfoo. This Foundry-backed run still completed;
that does not establish continuing API support. Recheck the Foundry contract
before another hosted run. The current Microsoft Learn judge table did not list
`gpt-6.2-sol`; actual service acceptance here is evidence for this batch only.
Costs remain Unknown without a checked price.

Official references, retrieved 2026-12-01:

* [Rubric evaluators](https://learn.microsoft.com/en-us/azure/foundry/concepts/evaluation-evaluators/rubric-evaluators).
* [Quality rubric evaluators](https://learn.microsoft.com/en-us/azure/foundry/concepts/evaluation-evaluators/quality-rubric-evaluators).

## Review cadence

Run deterministic regressions for affected changes. Revisit the dataset and
rubric after a prompt, retrieval profile, source version/status, contract,
permission or model change. Hosted judging is opt-in. Legal, compliance and
professional owners must review any operational interpretations; dataset sample
confirmation cannot replace those decisions.
