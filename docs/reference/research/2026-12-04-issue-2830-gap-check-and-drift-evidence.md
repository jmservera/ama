---
title: Issue 2830 gap check result and ZF-2025-0031 drift evidence
description: Live and local evidence for the gap check and baseline drift findings in the 4 December rehearsal (issue 2830)
ms.date: 2026-12-04
---

Scope: the two sections of the 4 December rehearsal named in issue #2830, "P1: The gap check result does not match the baseline" and "P1: Data drift on ZF-2025-0031". The environment is the synthetic demo (resource group `ama`, apps `ca-cutover-test-demo-api` and `ca-resident-demo`). No limit was raised, no role was assigned, no resident or Key Vault change was made, and no sign-in value is recorded here.

Evidence class: live reads and one live gap-check run on 2026-12-04 (API revision `ca-cutover-test-demo-api--0000335`), plus direct Decision-model probes and local unit tests. Case ids, counts and probabilities only.

## Live state before the fix (2026-12-04, about 11:42 UTC)

`python3 scripts/demo/check_demo_baseline.py --skip-deployment` before any change: 13 PASS, 0 FAIL, 3 BLOCKED (cold-start timeouts), 1 NOT RUN. The existing check passes every ZF-2025-0031 row, which is why it did not catch the drift in the issue.

Gap check on ZF-2025-0031, one run:

| Item | Live result | Source shown |
|---|---|---|
| EPC | uncertain, 0.708 | `epc-certificate.txt` |
| Survey | likely present, 0.994 | `condition-survey.txt` |
| Design | uncertain, 0.579 | `epc-certificate.txt` |
| Consent | likely missing, 0.005 | `epc-certificate.txt` |

Model calls: 2. Documents sent: the seeded `epc-certificate.txt` and `condition-survey.txt` (one call each). Documents held back by the intact-material rule: `epic113-probe-clean.txt`, `epic113-probe-pending.txt`, `demo-assessment-ZF-2025-0031.txt`, `epc-43-twyford-close.txt`. The generated PDFs are not sent. A second run straight afterwards abstained with `rate-limited` after one call, so the check must be run once and spaced out.

Case data on ZF-2025-0031: checklist EPC and Survey true, Design and Consent false; stage "Waiting for block programme"; documents include `epc-43-twyford-close.txt` (kind EPC, uploaded 2026-12-02 by the Programme Manager, no seed mark), `epic113-probe-clean.txt`, `epic113-probe-pending.txt` and `demo-assessment-ZF-2025-0031.txt`; handoff next action "Escalate overdue handoff to Aadi Kapoor; Aadi Kapoor remains accountable owner and must keep chasing Miguel Garcia." The default escalation target is the Programme Manager, who is also the accountable owner, so the template names the owner as the escalation target. ZF-2025-0029 shows the same pattern.

## Root causes

* Two model calls: the check sends one request per readable document, and two seeded text files qualify. Each item then takes the highest probability over all documents, so the source is whichever file scored highest, including a file of the wrong kind. That is why Design and Consent cite the EPC file.
* EPC uncertain: the seeded EPC text is thin and its "Recommended measures" line reads like a design schedule. Direct probes of the Decision model (2026-12-04, synthetic text only):

| Input | EPC | Design | Survey | Consent |
|---|---|---|---|---|
| Seeded EPC text alone | 0.713 | 0.658 | 0.010 | 0.003 |
| Seeded EPC and survey in one request | 0.668 | 0.527 | 0.939 | 0.001 |
| Clearer EPC text (rating, certificate reference, "general recommendations for information") alone | 0.897 | 0.054 | 0.006 | 0.002 |
| First clearer EPC variant plus survey in one request | 0.412 | 0.013 | 0.942 | 0.002 |

  Two points follow. Bundling documents does not fix the EPC result on its own; the seed text does. And the model is sensitive to wording, so the live result after a change can only be read by running the check against the deployed image. Some probes returned HTTP 429, which matches the abstain seen live.
* Label: the item shows the probability that the item is present next to the words "likely missing", so "likely missing, probability 0.01" reads backwards.
* Journey strip: the Assessment step is derived from the stage index (`Waiting for block programme` is past it), so it shows Done whatever the evidence says. Funding and Resident agreement already show "Earlier step not confirmed" when the evidence is absent; Assessment has no such rule.
* Stray files: the retired-case seed tool reverts only files carrying its own mark. The Twyford Close EPC and the pending probe file carry no mark, so `revert` cannot remove them.
* Next-action text: `escalation_next_action` always writes "Escalate ... to {target}" and names the accountable owner as a person who "must keep chasing" the proposed owner.

## Failing-then-passing checks

`scripts/demo/check_demo_baseline.py` gained the drift rows (documents on file, Assessment step, next action wording on ZF-2025-0031 and ZF-2025-0029) and, with `--with-model-call`, one gap-check run with four assertions. The unit tests in `scripts/demo/test_check_demo_baseline.py` were written first and failed on the missing functions (9 errors in 22 tests), then pass (22 tests) against fixtures of the 4 December live state (FAIL) and the fixed state (PASS).

Live run of the new check on 2026-12-04 at 12:10 UTC against the deployed, unfixed image (`--skip-deployment --with-model-call`, 20 PASS, 6 FAIL, 3 BLOCKED, 2 NOT RUN):

| Row | Live result |
|---|---|
| only the baseline documents on file | FAIL: `epc-43-twyford-close.txt`, `epic113-probe-pending.txt` |
| next action wording, ZF-2025-0031 and ZF-2025-0029 | FAIL: old "Escalate overdue handoff to Aadi Kapoor ... must keep chasing" text |
| EPC and Survey present, Design and Consent missing | FAIL: EPC uncertain 0.708, Design uncertain 0.579 |
| each item carries a real source | FAIL: Design and Consent cite an EPC file |
| 1 model call | FAIL: 2 calls |
| case unchanged | PASS (clock fields ignored) |
| Assessment step is not Done | PASS, but only because the check runs the repository copy of `case-workspace.js`; the deployed strip still showed Done at the start of the day |

The three BLOCKED rows are the sensor consent expiry, the AI release expiry and the resident-app permission, which have no staff read path.

## Local proof of the code changes

* Next action template: `test_overdue_next_action_leads_with_receiver_and_names_a_distinct_target` (src/core).
* Gap check: `test_two_documents_make_one_call_and_sources_follow_the_item_kind` and `test_chat_answer_labels_the_chance_present_and_cites_only_real_sources` (src/api); the 26 gap-check and document-analysis tests pass.
* Assessment strip: `test_assessment_is_not_done_while_the_design_is_absent` (src/api, runs the shipped JavaScript); the 35 journey tests pass.
* Seed tool: `test_repair_retires_unmarked_strays_and_refreshes_an_outdated_epc` (src/core).
* Accessibility baseline and content standard tests: 50 pass. `ruff check` and `ruff format --isolated --line-length 100 --check` pass on the changed Python files; `mypy` in `src/api` passes, and `mypy` in `src/core` reports 3 errors that exist without these changes (missing OTLP exporter stubs in `telemetry.py` and `device_provision.py`). Two `test_telemetry` tests fail for the same missing exporter module.

## Applying the fix to the live demo (after deployment)

The demo runs the deployed image, so these steps wait for a deployment of this commit. Neither was run from this session.

1. In the deployed environment run `python -m zava_forward.core.demo_document_seed repair-baseline`. It retires `epc-43-twyford-close.txt` and `epic113-probe-pending.txt`, replaces the seeded EPC file with the clearer text, and is audited and idempotent.
2. Run `python3 scripts/demo/check_demo_baseline.py --skip-deployment --with-model-call` once, at least a minute after any other model call.
3. If EPC is still below 0.8 or Design above 0.2, the seed text needs another revision; the thresholds stay as they are.

## Acceptance criteria

The issue's two criteria are not ticked. The per-criterion proven and unproven table, with the reason for every unproven row, is in the changes record, `.copilot-tracking/changes/2026-12-04-issue-2830-live-changes.md`. The table is repeated here.

| Criterion | Status | Evidence or reason |
|---|---|---|
| Gap check: EPC and Survey likely present, Design and Consent likely missing | Unproven live | Needs the deployed fix and the seed refresh. Local tests prove the status mapping; probes show EPC 0.897 and Design 0.054 for the clearer EPC text alone, but the bundled production request was not probed after the fix. |
| Each item carries a real source | Proven locally, unproven live | Local tests. The live check currently FAILs this row. |
| 1 model call | Proven locally, unproven live | Local test; the live check currently FAILs with 2 calls. |
| Case unchanged | Proven live | Live check row PASS before and after one gap-check run. |
| Label shows chance present | Proven locally | Chat answer and UI text tests; deployed UI unchanged until deployment. |
| Assessment shows Not done | Proven locally, unproven live | Journey test; the live row passes only against the repository script. |
| No `epc-43-twyford-close.txt` | Unproven live | Live check FAILs; removal needs `repair-baseline` after deployment. |
| Probe files resolved | Unproven live | Same command; `epic113-probe-clean.txt` stays because the runbook uses it. |
| Next-action text corrected, ZF-2025-0029 included | Proven locally, unproven live | Template test; live check FAILs for both cases until deployment. |
| Each field in `check_demo_baseline.py` | Proven | Failing-first unit tests and the live run above. |

## Boundaries

* The demo runs the deployed image, so no code fix is visible live until the coordinator deploys it. Live criteria that need the new code are reported as unproven for that reason, with the exact command to run afterwards.
* No direct write to demo data was made. Removing the stray files and re-seeding the EPC text go through `python -m zava_forward.core.demo_document_seed`.
* ZF-2025-0029 also holds a Twyford Close EPC and survey file. That is outside the named scope and was left alone.
