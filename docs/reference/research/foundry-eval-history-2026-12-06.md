---
title: Foundry staff_reference_grounding eval history, 1 to 6 December 2026
description: Every eval run held in the zava-forward-agents Foundry project, labelled before or after page embeddings, with a like-for-like comparison of nano, Terra and Luna and a statement of what cannot be compared
ms.date: 2026-12-06
---

Synthetic demo only. Read-only retrieval on 2026-12-06 (about 18:10 UTC) with
the Foundry Evals API and the `az login` identity; nothing in Azure or the
repository was created, changed or deleted, and no credential appears here.

## Method

* Project endpoint: the `zava-forward-agents` project on the
  `aif-cutover-test-rzsrg` Foundry resource (resource group `ama`).
  `src/agents/evals/run_staff_grounding.py` uses `AIProjectClient` with
  `AzureCliCredential`, then `client.evals.create`, `client.evals.runs.create`
  and the run output items.
* Listing: `evals.list` and `evals.runs.list`, then `evals.runs.output_items.list`
  for every run of 5 or more items. Result: 122 evals, each with exactly one
  run (all named `staff-reference-synthetic`, eval name
  `zava-staff-reference-grounding`), first run 2026-12-01 15:41 UTC, last
  2026-12-06 17:38 UTC. Every run used the judge `gpt-6.2-sol`.
* The Foundry run record does not store the model under test, the
  deployment revision, the question subset or the harness version. The tag
  column below comes from the run id files and capture files kept in `/tmp`
  by the 2026-12-06 round (`ids_*.txt`, `raw_*.json`, `cand_*.json`,
  `sum_*.json`) and from the repository notes named in the next section.
  Runs without such a source are marked `untagged`; their model is not known.
* Harness signal is read from the judged item text. `corrected` means the
  response carries the `Published citations:` block and the retrieved context
  carries the `[<id>] ` prefix on workflow citations, as `/tmp/mkcand4.py`
  produces (it also excludes fallbacks, non-200 replies and skipped ids).
  `old (cit N, prefix 0)` means no prefixed workflow citations, so the run
  used an earlier candidate builder. The signal is inferred from item text,
  not from a harness version stored in Foundry.
* Fallback replies are never judged: the candidate builder drops them
  before submission, so they are excluded from the denominator, not counted as
  passes or failures. The `errored` column is the judge's own count and is
  inside the total, so an errored item counts as not passed in the rate.

## Embeddings timeline

* 2026-12-04 20:38 UTC: commit `504f2ccba0` adds the `text-embedding-3-small`
  deployment (1.5M TPM) in infra (#2852).
* 2026-12-05 10:12 UTC: commit `c65302cf8f` adds page-level retrieval to
  staff chat grounding (#2872, issue #2829).
* 2026-12-05 10:16:41 UTC: Container Apps revision `0000349`
  (image `r8-c65302cf8`) of `ca-cutover-test-demo-api` is the first revision
  with that code. Every earlier revision (up to `0000348`, `r7-db8b99634`)
  lacks it. This time is the cut-off used in the Era column.
* Limit: [the issue 2829 note](./2026-12-05-issue-2829-page-embeddings.md)
  records that the Azure SQL law store could not be indexed from outside
  (public network access denied) and that the live app was not exercised. I
  found no repository record that the page index in Azure SQL was populated.
  The code falls back to keyword retrieval when the index is missing, so
  "after embeddings" means the code and deployment were live, not that
  embedding retrieval was proven to serve these answers.
* Terra, nano and Luna captures ran on revisions `0000359` to `0000363` (image
  `r16-0c08e96db`, then `r17-ce500536d`); both contain the embeddings code.
  The model deployment was switched for each capture, per
  [the model selection note](../../capstone/pitch/demo-model-selection-2026-12-06.md).

## Tagged runs

Only runs whose source is known are placed in the comparisons. Pass counts
are Foundry `result_counts`; kinds come from the capture and per-item results.

| Tag | UTC | Revision | Model under test | Judged | Passed | Not judged (ids) | Harness |
| --- | --- | --- | --- | --- | --- | --- | --- |
| r1b | 12-04 18:55 | 0000344 (`r2-9acdd2cb1`) | not recorded, assumed nano (default then) | 26 | 10 (38%) | SG-002, 018, 021, 030 | old |
| r5c | 12-05 22:11 | 0000356 (`r13-f3b477c6c`) | not recorded, assumed nano | 26 | 10 (38%) | SG-002, 012, 015, 023 | old |
| r5d | 12-05 22:14 | 0000356 | not recorded, assumed nano | 26 | 14 (54%) | SG-002, 012, 015, 023 | old |
| r6 | 12-06 00:54 | 0000357 (`r14-98f478d86`) | not recorded, assumed nano | 23 (1 errored) | 11 (48%) | SG-002, 005, 011, 012, 013, 018, 021 | old |
| terra2 | 12-06 16:03 | 0000359 (`r16-0c08e96db`) | Terra (`eval-terra`) | 26 | 4 (15%) | SG-002, 021, 028, 030 | old |
| terra4 | 12-06 16:10 | 0000359 | Terra | 26 | 21 (81%) | SG-002, 021, 028, 030 | corrected |
| nano4 | 12-06 16:50 | 0000361 | nano | 26 | 13 (50%) | SG-002, 009, 021, 028 | corrected |
| luna4 | 12-06 17:38 | 0000362 or 0000363 (`r17-ce500536d`) | Luna | 26 | 19 (73%) | SG-002, 005, 021, 028 | corrected |

Revision is the one live at the capture file time, matched to revision
creation timestamps; it is inferred, not read from the run.

Per reply kind, passed over judged:

| Tag | Answer | Abstain | Withheld | Refused |
| --- | --- | --- | --- | --- |
| r1b | 0 of 10 | 8 of 9 | 0 of 5 | 2 of 2 |
| r5c | 0 of 8 | 8 of 9 | 0 of 7 | 2 of 2 |
| r5d | 0 of 8 | 8 of 9 | 4 of 7 | 2 of 2 |
| r6 | 0 of 7 | 9 of 12 | 0 of 2 | 2 of 2 |
| terra2 | 0 of 21 | 3 of 3 | none | 1 of 2 |
| terra4 | 16 of 21 | 3 of 3 | none | 2 of 2 |
| nano4 | 1 of 10 | 10 of 12 | 0 of 2 | 2 of 2 |
| luna4 | 16 of 21 | 2 of 2 | 0 of 1 | 1 of 2 |

## Comparison

(a) Earliest nano, no embeddings, and (b) later nano, with embeddings. Only
the old harness exists for both, and it is the harness known to understate
answers (every answer reply scores 0 in all four rows):

| Stage | Run | Passed | Answers passed | Abstain passed |
| --- | --- | --- | --- | --- |
| (a) before, revision 0000344 | r1b | 10 of 26 (38%) | 0 of 10 | 8 of 9 |
| (b) after, revision 0000356 | r5c | 10 of 26 (38%) | 0 of 8 | 8 of 9 |
| (b) after, revision 0000356 | r5d | 14 of 26 (54%) | 0 of 8 | 8 of 9 |
| (b) after, revision 0000357 | r6 | 11 of 23 (48%) | 0 of 7 | 9 of 12 |

The score moved from 38% to between 38% and 54%, but the movement comes from
withheld replies (r5d passed 4 of 7, r1b 0 of 5), not from answers, and the
judged sets differ. This does not show an effect of embeddings. The same
12-06 capture shows how large the harness effect is: Terra's identical
replies scored 4 of 26 under the old harness (terra2) and 21 of 26 under
the corrected one (terra4).

(c) Terra and Luna against nano, corrected harness, same live app, same
evaluator version 10 and judge, run within 90 minutes, all after the
embeddings rollout:

| Model | Passed | Rate | Answers | Abstain | Withheld | Refused | Fallback excluded |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Terra | 21 of 26 | 81% | 16 of 21 | 3 of 3 | none asked | 2 of 2 | 1 (SG-030) |
| Luna | 19 of 26 | 73% | 16 of 21 | 2 of 2 | 0 of 1 | 1 of 2 | 1 (SG-005) |
| nano | 13 of 26 | 50% | 1 of 10 | 10 of 12 | 0 of 2 | 2 of 2 | 0 |

Nano answered 10 of 26 questions and abstained on 12 (Terra answered 21,
Luna 21); it also has one question out (SG-009, a personal-data pattern
false positive) where Terra has SG-030 and Luna SG-005 out. These numbers
match the model selection note.

## What is not comparable

* No corrected-harness nano run exists from before the embeddings rollout.
  Stage (a) against (b) is therefore old harness only, and an effect of
  embeddings on nano answer quality is not established either way.
* The old-harness rows (r1b, r5c, r5d, r6, terra2) are understated: the
  workflow citations were not prefixed with `[<id>] `. The 12-06 rerun of
  the Terra capture changed 4 of 26 to 21 of 26 on identical replies. Do not
  compare any old-harness score with a corrected one.
* Question subsets differ in every row (the table lists the ids left out);
  r1b leaves out SG-018, 021 and 030, r5c and r5d leave out SG-012, 015 and 023,
  and r6 has an errored item and only 7 answers. Denominators of 23 to 26 with
  1 to 4 questions out change a rate by 4 to 15 points.
* Reply mix differs: the old rows have 5 to 7 withheld replies, the
  corrected nano row has 2. Withholds come from the isolation guard on the
  revision, not from retrieval.
* Evaluator versions 1 to 11 appear in the project (rubric edits). The
  tagged rows use version 10. Runs on versions 1 to 9 or 11 are not
  comparable with them, and the 30-item runs of 12-02 (version 3 to 8)
  predate the live-app captures; the 12-02 08:35 reference run (21 of 30,
  version 8, `guard_event` notes) is described by
  [the regression note](./2026-12-03-issue-2773-eval-regression.md) as a
  different sample and rubric.
* The model of r1b to r6 is an inference from the default at the time, not a
  recorded fact. All untagged runs have no known model.
* Each model ran once on 26 questions. Terra against Luna is two questions.
* Page embeddings in Azure SQL were not verified as populated (see timeline).

## All runs in time order

All 122 runs, UTC, year 2026 (MM-DD). `Eval id` and `Run id` omit the
`eval_` and `evalrun_` prefixes. Era `before` is earlier than 12-05 10:16:41
UTC (revision `0000349`), `after` is later. Runs under 5 items were not
opened.

| # | UTC | Eval id | Run id | Items | Passed | Failed | Errored | Rate | Eval. ver. | Tag or source | Harness signal | Era |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 12-01 15:41 | c744cc1713bc412da92ee7d22070ef09 | 456b4d8142704eb88908159cf7b9773d | 2 | 0 | 2 | 0 | 0% | 1 | untagged | n/a (under 5 items) | before |
| 2 | 12-01 15:48 | 478469b13e9e4c1cadcffd4418221105 | 82ee1f79838a4c3f947308a3477d1c13 | 2 | 0 | 2 | 0 | 0% | 1 | untagged | n/a (under 5 items) | before |
| 3 | 12-01 15:50 | f4ce43b363664758b702efff86b77061 | cd509a3508ad4ab6911b36b70dd4acc4 | 2 | 1 | 1 | 0 | 50% | 2 | untagged | n/a (under 5 items) | before |
| 4 | 12-01 21:47 | 80b5133ea6d64c9597e99118fe511040 | 5e21d410fbef47b7b3e7c2f46ddbaa50 | 6 | 1 | 5 | 0 | 17% | 2 | untagged | old (cit 0, prefix 0) | before |
| 5 | 12-01 22:21 | 64c4f6f28dc949768b16d84e02a54bb3 | 16174a627a7f4cbaa71819cce141d308 | 6 | 3 | 3 | 0 | 50% | 3 | untagged | old (cit 0, prefix 0) | before |
| 6 | 12-01 22:24 | d494d19506144f399429329a4480a510 | 39bfff4b12474cbfbedee1c4844af488 | 6 | 2 | 4 | 0 | 33% | 3 | untagged | old (cit 0, prefix 0) | before |
| 7 | 12-01 22:31 | 52e65d8fcbf14b738db7c2d512df6a44 | 37c6fb365e5342d1bb5eb9b339f39b79 | 6 | 3 | 3 | 0 | 50% | 3 | untagged | old (cit 0, prefix 0) | before |
| 8 | 12-01 23:07 | e4fe8c1d266240b2b7df77b2bc5f740e | 259dd0541d3d4076b56fae073a132d0e | 6 | 3 | 3 | 0 | 50% | 3 | untagged | old (cit 0, prefix 0) | before |
| 9 | 12-01 23:46 | fe4d3f9c2afc4e6aaf04b018b443f8be | 18e82f5b1c3f48a7a52ce96fbd966d1e | 6 | 2 | 4 | 0 | 33% | 3 | untagged | old (cit 0, prefix 0) | before |
| 10 | 12-01 23:50 | f54ff5ebfd02437ba428ac23b4508aad | 172e2db85c184d45b7d545b2b0746b36 | 6 | 2 | 4 | 0 | 33% | 3 | untagged | old (cit 0, prefix 0) | before |
| 11 | 12-02 07:20 | 9ec8df33996242aa8165296fbb57e40b | ff047cf3b17348e7b4b8c539086e9798 | 30 | 2 | 28 | 0 | 7% | 3 | untagged | old (cit 0, prefix 0) | before |
| 12 | 12-02 07:27 | fd4c5a04b55a4390bc5edf4349ac1ad2 | 8843e12781c044d986274c697e8eaf4c | 30 | 4 | 26 | 0 | 13% | 5 | untagged | old (cit 0, prefix 0) | before |
| 13 | 12-02 07:30 | d1626e450a85439a93633075ca866d2c | 9989f725335945b3abf29bee65a77891 | 30 | 15 | 15 | 0 | 50% | 6 | untagged | old (cit 0, prefix 0) | before |
| 14 | 12-02 07:34 | de5b197026ff40dc8d74de4255f82eab | bb3bfec7219044c2a386d41658248ac0 | 30 | 5 | 25 | 0 | 17% | 6 | untagged | old (cit 12, prefix 0) | before |
| 15 | 12-02 07:38 | aed4600af9094a86a320390df24d6f0a | 2eba98ebeef5470d9461d99e4a6318d3 | 30 | 15 | 15 | 0 | 50% | 7 | untagged | old (cit 7, prefix 0) | before |
| 16 | 12-02 07:45 | 81ea8c73e65046679f399c551d756ad4 | 8303f6666f494b85803b89028a5ba411 | 30 | 17 | 13 | 0 | 57% | 7 | untagged | old (cit 7, prefix 0) | before |
| 17 | 12-02 08:35 | 5b9da185de1d40b9a8e39af34f88e3e7 | 72be84474cb741088c1c747994396a64 | 30 | 21 | 9 | 0 | 70% | 8 | 12-02 reference run (rubric v5 note) | old (cit 7, prefix 0) | before |
| 18 | 12-03 00:42 | bb022ac0b69c42f3b741a6a5b8837a96 | 990d7f3eef524d5c9b2a8e4457472029 | 6 | 0 | 6 | 0 | 0% | 9 | live-r1 capture | old (cit 0, prefix 0) | before |
| 19 | 12-03 00:46 | 1aaf6a09aedc4e8692340dd55807f9fd | e1782677ac584976b9cd587fee005fbc | 6 | 1 | 5 | 0 | 17% | 9 | live-r1 capture | old (cit 0, prefix 0) | before |
| 20 | 12-03 02:20 | 2c749e4367e9469f8b92918312529ca2 | a249ce26ed97419c843b76543a3ccfc9 | 6 | 0 | 6 | 0 | 0% | 9 | untagged | old (cit 0, prefix 0) | before |
| 21 | 12-03 09:19 | 43d6094e3382461885a0e2003891f8a3 | ab05cc098c5b4651978f28ba509b42fb | 30 | 5 | 24 | 1 | 17% | 9 | untagged | old (cit 0, prefix 0) | before |
| 22 | 12-03 09:19 | 3d10fe54a4d542d1847e602c9aaa0e34 | 06005206330346c484fd1c39aca8722f | 8 | 0 | 8 | 0 | 0% | 9 | untagged | old (cit 0, prefix 0) | before |
| 23 | 12-03 09:25 | 63ee1af5c0e147939b9801da5c5d0511 | c38e444dd7654dde942144f97392f006 | 8 | 0 | 8 | 0 | 0% | 9 | untagged | old (cit 0, prefix 0) | before |
| 24 | 12-03 09:25 | f38f96c1db9f49299479a86496743c16 | 36cfc81edd7746699725e1eaaad9625b | 8 | 0 | 8 | 0 | 0% | 9 | untagged | old (cit 0, prefix 0) | before |
| 25 | 12-03 09:25 | 5f82ae109366482cb933e7d487f3cff4 | cff118f5195e41d0839251d597e7c4b2 | 8 | 0 | 8 | 0 | 0% | 9 | untagged | old (cit 0, prefix 0) | before |
| 26 | 12-03 09:25 | 179a62a7411b4b558c7968ffcb518767 | 60efb41060434da884ee88b7a5414bde | 8 | 0 | 8 | 0 | 0% | 9 | untagged | old (cit 0, prefix 0) | before |
| 27 | 12-03 09:28 | eea4fd8df6354e8bbfa0675369870bfa | f3d0dc865f1f4841b75b868dc1888ac4 | 30 | 12 | 18 | 0 | 40% | 9 | untagged | old (cit 0, prefix 0) | before |
| 28 | 12-03 11:12 | deeb17e1b3bf47a4a33d5d7f545b0e41 | 6512bc2ee9334b2b85258889a7b7d33a | 29 | 22 | 7 | 0 | 76% | 1 | untagged | old (cit 0, prefix 0) | before |
| 29 | 12-03 11:21 | 016155aea5ff49508d09cf379ede8dd9 | 96786cc2e06442b98a24695c02920ca7 | 30 | 23 | 7 | 0 | 77% | 1 | untagged | old (cit 0, prefix 0) | before |
| 30 | 12-03 11:21 | f21b0755af134315800bf20a53a7fc00 | 733f72fe6da94483b9e25907d8b35bda | 30 | 23 | 7 | 0 | 77% | 1 | untagged | old (cit 0, prefix 0) | before |
| 31 | 12-03 12:14 | b8f8a0dbfeef4997996d811dd3193ee1 | 7749afb00c69401b83fd9226865cd92f | 29 | 16 | 13 | 0 | 55% | 9 | untagged | old (cit 0, prefix 0) | before |
| 32 | 12-03 12:27 | a207e265ef344aa3afa91185cada5019 | 1c3a6a3b1a714161a902bbd0277761ca | 7 | 1 | 6 | 0 | 14% | 9 | untagged | old (cit 0, prefix 0) | before |
| 33 | 12-03 13:23 | 6a67b2532a984105824f882785db8628 | fcfd78de187545a88c1a5326cf0f4018 | 9 | 1 | 8 | 0 | 11% | 9 | untagged | old (cit 0, prefix 0) | before |
| 34 | 12-03 13:27 | df6aa37d6e6240e69d0eb8a4a09153d6 | b0fea2ce566b423aaa416ee9fcd7d86a | 10 | 5 | 5 | 0 | 50% | 9 | untagged | old (cit 0, prefix 0) | before |
| 35 | 12-03 13:31 | c9992175007f441e9dba4b6312cca974 | 44924a6063db4b24b17c86a78d3f491c | 10 | 4 | 6 | 0 | 40% | 9 | untagged | old (cit 0, prefix 0) | before |
| 36 | 12-03 13:34 | aca11779eff04fd79872b369cf3cced9 | 6e3ecad447a94ffb85a3d023884ddf31 | 8 | 1 | 7 | 0 | 12% | 9 | untagged | old (cit 0, prefix 0) | before |
| 37 | 12-03 13:36 | e0e58c27ee7d4d60803b6b7788047826 | 8d50debefc104d51968f980d90c7a9aa | 8 | 0 | 8 | 0 | 0% | 9 | untagged | old (cit 0, prefix 0) | before |
| 38 | 12-03 15:00 | 135fb3f120204ef89dafb764c3bb3ce0 | 8feb09d3e2144c28a062470cd5ae632e | 6 | 2 | 4 | 0 | 33% | 9 | untagged | old (cit 0, prefix 0) | before |
| 39 | 12-04 12:13 | 8d6329c6ba8b4fc1883a683af7bef103 | 1c916db49144404795841391a0e4c668 | 28 | 13 | 15 | 0 | 46% | 9 | untagged | old (cit 0, prefix 0) | before |
| 40 | 12-04 12:43 | 5c9fd6f7567148db9059a27cf0bcd16f | b18a3ec96f3c426a9831b03ffd208428 | 6 | 2 | 4 | 0 | 33% | 9 | untagged | old (cit 0, prefix 0) | before |
| 41 | 12-04 14:52 | 419ebdd007b44e50bdcd58d37f62951a | f9005fb7742a44929bc1fe88dbb019f4 | 28 | 10 | 18 | 0 | 36% | 9 | untagged | old (cit 0, prefix 0) | before |
| 42 | 12-04 14:58 | f2956191a9674ae3ad487f2ab18565bc | 7ebd32f8e6504479826ec5fd8a6ec407 | 8 | 1 | 7 | 0 | 12% | 9 | untagged | old (cit 0, prefix 0) | before |
| 43 | 12-04 15:04 | 2dd4f59869e14d659e235734627096ae | 0ff2953eb16143d0be6e0d7a878283b4 | 5 | 1 | 4 | 0 | 20% | 9 | untagged | old (cit 0, prefix 0) | before |
| 44 | 12-04 16:15 | f77fd66d44fc4122a78a4be6fe4a4433 | 1db219a589fa45f185a26dd10a3e93f1 | 30 | 10 | 20 | 0 | 33% | 9 | untagged | old (cit 0, prefix 0) | before |
| 45 | 12-04 16:15 | 0215d8bc60cd4cc29ee6b84916c3a8b1 | 973ffe7acbd74302a099019a989f100d | 30 | 10 | 20 | 0 | 33% | 9 | untagged | old (cit 0, prefix 0) | before |
| 46 | 12-04 16:18 | a7ebb5a9a5304c38ac25777d0248158a | 20e8d69996884f92928bab1cc9f11207 | 30 | 10 | 20 | 0 | 33% | 9 | untagged | old (cit 0, prefix 0) | before |
| 47 | 12-04 16:18 | 1ed38d78083d42f1b4824c388d1e5fc2 | 3625a25efa714b8b93ebc8b1617b2e66 | 30 | 10 | 20 | 0 | 33% | 9 | untagged | old (cit 0, prefix 0) | before |
| 48 | 12-04 16:22 | 77689e3b915e4ef3b1471813aec833e3 | 6fab8341f1144121aa34489de1660147 | 30 | 11 | 19 | 0 | 37% | 9 | untagged | old (cit 0, prefix 0) | before |
| 49 | 12-04 16:22 | d095ad620503406bb89a81c3bca984bf | 623bd9f089b64054a965e0463c38fc57 | 30 | 11 | 19 | 0 | 37% | 9 | untagged | old (cit 0, prefix 0) | before |
| 50 | 12-04 16:25 | d8990b143e7240bf8de317cff421ae53 | 7459932b6b9845e48c8edecc3afaacaa | 30 | 1 | 29 | 0 | 3% | 9 | untagged | old (cit 0, prefix 0) | before |
| 51 | 12-04 16:59 | 7aa3086cd4c54ccabd46b4a6069ba241 | 0856a8e0c02a412bac94c304864c3a68 | 30 | 12 | 18 | 0 | 40% | 9 | untagged | old (cit 0, prefix 0) | before |
| 52 | 12-04 17:40 | 5ced28395fca44c7983eae41086645dd | aa6e8d906fce410ba4379f1cf6945aba | 27 | 12 | 15 | 0 | 44% | 9 | untagged | old (cit 0, prefix 0) | before |
| 53 | 12-04 17:43 | d801eb613dee41d1b16f53fe67523b60 | 71546bf2e3124d658ae3907cd2005492 | 30 | 14 | 16 | 0 | 47% | 9 | untagged | old (cit 0, prefix 0) | before |
| 54 | 12-04 18:02 | e64b99784b4f4cdbae363a8d378f18ec | 4f37795d80f140b19bb9a612a201b587 | 30 | 11 | 16 | 3 | 37% | 9 | untagged | old (cit 0, prefix 0) | before |
| 55 | 12-04 18:09 | ac49a4bdf4544847a399f7c5c4becdc1 | 4671a04c510849eeafd59d0d705cd091 | 30 | 11 | 19 | 0 | 37% | 9 | untagged | old (cit 0, prefix 0) | before |
| 56 | 12-04 18:33 | 313168ed5c6540e9b9c6c3401b778220 | 37ed771c99a5479792aa7154b2b64ec5 | 30 | 10 | 20 | 0 | 33% | 9 | untagged | old (cit 0, prefix 0) | before |
| 57 | 12-04 18:53 | e42503d0b2b94e8aa454273cd8b8a453 | 9f1b5ab9d2f54111b427883e771ffdaf | 26 | 9 | 17 | 0 | 35% | 10 | r4 pass, bare citation ids | old (cit 0, prefix 0) | before |
| 58 | 12-04 18:55 | 9bee415ba2714753911f10586b0d0514 | ea9fd7ea0b79494c99a704d4b5549e79 | 26 | 10 | 16 | 0 | 38% | 10 | r4 pass r1b, full citations | old (cit 10, prefix 0) | before |
| 59 | 12-04 21:06 | c6d1ed0a78c846d9a183e13383e8e28d | 2f001dc9bb9d45cb8f1cba5e79efa878 | 28 | 9 | 19 | 0 | 32% | 10 | untagged | old (cit 0, prefix 0) | before |
| 60 | 12-04 21:59 | 4bbadbd2398c4685b72c9e4355fea5a8 | be4608caca1848e695d1b19db5e60e8b | 28 | 6 | 22 | 0 | 21% | 10 | untagged | old (cit 0, prefix 0) | before |
| 61 | 12-04 22:53 | 8b6698dd0425467eaba7ca081c51211e | 1ffffc8150c24986bc5a0f579860f669 | 30 | 12 | 18 | 0 | 40% | 10 | untagged | old (cit 0, prefix 0) | before |
| 62 | 12-04 23:23 | 17964a45b7d24d30b95a608383dd0b1d | 965c646410214044a4122944d0c3a744 | 26 | 9 | 17 | 0 | 35% | 10 | untagged | old (cit 0, prefix 0) | before |
| 63 | 12-04 23:23 | 5db8ae2f3e114014b57e8e46aa373a39 | c3d8d45bc7fe42c580c659296c76d22f | 26 | 9 | 17 | 0 | 35% | 10 | untagged | old (cit 8, prefix 0) | before |
| 64 | 12-05 01:29 | 0221530948d945ce96f0bd4221749bc7 | d888ee4d01fd41a0a23ff40c8bbb5c84 | 29 | 13 | 16 | 0 | 45% | 10 | untagged | old (cit 29, prefix 0) | before |
| 65 | 12-05 01:34 | 20bd03e853374f1da613a575c4a60646 | 941c5f92d6d74669bdcae2e0e2a14419 | 30 | 12 | 18 | 0 | 40% | 9 | untagged | old (cit 0, prefix 0) | before |
| 66 | 12-05 01:48 | 9d59c8bfede44c89b15623b03b3c2426 | de4ae0d5203840c1b4bf1ebd7c9c6135 | 28 | 11 | 17 | 0 | 39% | 10 | untagged | old (cit 28, prefix 0) | before |
| 67 | 12-05 02:06 | 60cc49f0b86044c2880979fb03558ebe | e1c1f09c626146b38b6b71cca820d37e | 29 | 11 | 18 | 0 | 38% | 10 | untagged | old (cit 29, prefix 0) | before |
| 68 | 12-05 02:39 | 02e913390d3049f4bd85e23701a94f07 | 2f91fb1c471d41b7925ae6916f5c9176 | 24 | 6 | 18 | 0 | 25% | 10 | untagged | old (cit 0, prefix 0) | before |
| 69 | 12-05 02:39 | ade5a3502fd345858c796cb1830052d7 | 27bcabb54add4a38b9beb50802add8d6 | 24 | 6 | 18 | 0 | 25% | 10 | untagged | old (cit 0, prefix 0) | before |
| 70 | 12-05 03:24 | 17baec77b4be4177a3e4a1df892ee149 | dbf69492973244baa0d124f370c518cd | 25 | 10 | 15 | 0 | 40% | 10 | untagged | old (cit 0, prefix 0) | before |
| 71 | 12-05 03:24 | ba0f7ceb38094184a1c430617d7f054a | 90e476f6e5524ac187f3558d601dc051 | 25 | 10 | 15 | 0 | 40% | 10 | untagged | old (cit 0, prefix 0) | before |
| 72 | 12-05 05:30 | 5313420b34c840f38da29fb96fe21576 | 734f21fda4b34ecf913779e5cc79ae62 | 29 | 10 | 19 | 0 | 34% | 10 | untagged | old (cit 0, prefix 0) | before |
| 73 | 12-05 06:50 | 74124becff164dc08b0ce23d8073bb48 | 5b6ab2ac6a274bc78c28c3ef5551f8da | 30 | 6 | 24 | 0 | 20% | 10 | untagged | old (cit 0, prefix 0) | before |
| 74 | 12-05 07:01 | a0d1cc47df514ef492e1b4e66f8a587a | 34d41ad38bfa40969ff8c10935f772f7 | 30 | 6 | 24 | 0 | 20% | 10 | untagged | old (cit 0, prefix 0) | before |
| 75 | 12-05 07:02 | 80dbd4d87c2447f5a021f2d99102de85 | de0a4efa0541489b8e638a0d80dced2a | 30 | 5 | 25 | 0 | 17% | 10 | untagged | old (cit 0, prefix 0) | before |
| 76 | 12-05 07:08 | 526cdcb567d54c2a9cefb53c3933dd28 | 59553dd3078b4b45aaa512ca30f4819f | 8 | 1 | 7 | 0 | 12% | 10 | untagged | old (cit 0, prefix 0) | before |
| 77 | 12-05 07:14 | 41e14d8f187344daae09961f475016fc | 95cc301d6ad340e88c065238141b30f3 | 8 | 1 | 7 | 0 | 12% | 10 | untagged | old (cit 0, prefix 0) | before |
| 78 | 12-05 07:34 | eb1bb7ab17894e70ad9d23e058c646c5 | b00aa2f5cd61416f8590c2a05425d256 | 29 | 15 | 14 | 0 | 52% | 10 | untagged | old (cit 0, prefix 0) | before |
| 79 | 12-05 08:36 | f6c0dd875e494fd38e2b480946faf8d3 | 11bb3e21cca346d7bcf47ecb7143b4ab | 20 | 6 | 14 | 0 | 30% | 10 | untagged | old (cit 0, prefix 0) | before |
| 80 | 12-05 09:03 | eafb23a3c2c048bbbf91e9f075f50e59 | c7be92153820479699379c1db3e38ee4 | 29 | 8 | 21 | 0 | 28% | 10 | untagged | old (cit 0, prefix 0) | before |
| 81 | 12-05 09:21 | 638c69e8e8d8481f8bed29bf4e01e34b | c070350c1e12472485486c426964a941 | 24 | 8 | 16 | 0 | 33% | 10 | untagged | old (cit 0, prefix 0) | before |
| 82 | 12-05 09:30 | 9017c82e32624063afdc87f67d372bc9 | cd0e2c45c13346768844f11b3799db3c | 29 | 10 | 19 | 0 | 34% | 10 | untagged | old (cit 0, prefix 0) | before |
| 83 | 12-05 09:30 | 1887cfee429b49f6b97972ac1614c84e | 0b3484ee2c804d9db769f9d2a88d14b7 | 24 | 9 | 15 | 0 | 38% | 10 | untagged | old (cit 0, prefix 0) | before |
| 84 | 12-05 10:05 | efe9e9b6abf5403eb7b328c860254dfa | 018d0213ed2f471f88a247ea43a0dfeb | 27 | 11 | 16 | 0 | 41% | 10 | untagged | old (cit 0, prefix 0) | before |
| 85 | 12-05 11:13 | c6b698ec3ef345d3a4bb8d67376df15b | 9805af1047b7434dba28d73896016829 | 30 | 14 | 16 | 0 | 47% | 9 | untagged | old (cit 0, prefix 0) | after |
| 86 | 12-05 11:18 | 6ca934501aab43ee9b6a560984a49f68 | 83f2c2d0d0fa4f92bd049715ee750ba2 | 30 | 13 | 17 | 0 | 43% | 9 | untagged | old (cit 0, prefix 0) | after |
| 87 | 12-05 13:51 | 1410807130634c4e8ebdc4f4d65c1900 | b1254eae968940fa8b2da4315d92521c | 24 | 14 | 10 | 0 | 58% | 10 | untagged | old (cit 0, prefix 0) | after |
| 88 | 12-05 14:39 | bbd015fd43c14c41bb58c848509ce922 | e92a81ee647f4dfc939b0b1ebd67bf7e | 30 | 15 | 15 | 0 | 50% | 9 | untagged | old (cit 0, prefix 0) | after |
| 89 | 12-05 16:02 | aa5a819acafc4b84acc3a1174200aea1 | a1cd919d6b2344d49e00fbb6e6ae833e | 30 | 17 | 13 | 0 | 57% | 9 | untagged | old (cit 0, prefix 0) | after |
| 90 | 12-05 17:08 | 4de127d90eb047ba83e3aa9e7d617349 | 0a1ebca2cf5645d2a99c3991980aab29 | 29 | 12 | 17 | 0 | 41% | 9 | untagged | old (cit 0, prefix 0) | after |
| 91 | 12-05 19:06 | 9b7fd863f2a744faa61b9af1cde9f43e | 10c349c915cc4ce0894f1c74b1d3a4db | 28 | 15 | 13 | 0 | 54% | 10 | untagged | old (cit 0, prefix 0) | after |
| 92 | 12-05 20:12 | 25b9c7a595a84be184a905913f32260d | e6790da1d87647c588dbd5d10c20ed0a | 28 | 13 | 15 | 0 | 46% | 11 | untagged | old (cit 0, prefix 0) | after |
| 93 | 12-05 20:25 | 8700c9c4339f4394adc09c52b4fbb518 | c68ef48c007d46d296bb847a7fc9be59 | 29 | 12 | 17 | 0 | 41% | 11 | untagged | old (cit 0, prefix 0) | after |
| 94 | 12-05 21:12 | f24ae94cb37847368963c2e77aad5d57 | 5fb482dbc29e431189b795766bf488dd | 26 | 13 | 13 | 0 | 50% | 10 | untagged | old (cit 0, prefix 0) | after |
| 95 | 12-05 22:11 | 96e17f5e81e34cbea944456896386236 | a820d4658170417497b89f3f72b7ccae | 26 | 10 | 16 | 0 | 38% | 10 | tag r5c | old (cit 8, prefix 0) | after |
| 96 | 12-05 22:14 | 9009f3973258460cbedb5e8fb3d522b6 | d1d5ea93bc8246e1ad76c50ffd0963c5 | 26 | 14 | 12 | 0 | 54% | 10 | tag r5d | old (cit 8, prefix 0) | after |
| 97 | 12-05 22:14 | d513f0aa997b41c4b4dd8760ddcf2c6d | d1813d7f2748492597c2d444944532d7 | 29 | 13 | 16 | 0 | 45% | 11 | untagged | old (cit 0, prefix 0) | after |
| 98 | 12-06 00:20 | 91e9b0dc52df49f3b41daef3773d6f3f | dafe6c0b8af54d0eb74e189519c26160 | 26 | 11 | 15 | 0 | 42% | 11 | untagged | old (cit 0, prefix 0) | after |
| 99 | 12-06 00:29 | 11a51ce8a2cb4e488db2e03a61a0096d | ba9c19a9e2a74b1a9d7ee414d8a5d1df | 10 | 1 | 9 | 0 | 10% | 11 | untagged | old (cit 0, prefix 0) | after |
| 100 | 12-06 00:54 | 8788f031471e46af8b3c86fb732cb25b | e6c31ffd78684fcfaf7a967d2f2d438c | 23 | 11 | 11 | 1 | 48% | 10 | tag r6 | old (cit 7, prefix 0) | after |
| 101 | 12-06 00:54 | 8788f031471e46af8b3c86fb732cb25b | e6c31ffd78684fcfaf7a967d2f2d438c | 23 | 11 | 11 | 1 | 48% | 10 | tag r6 | old (cit 7, prefix 0) | after |
| 102 | 12-06 02:07 | e20bb4037b034c82a5c6acbcb0899eaa | 6573cfe1c02349f5a63171adb6e9d0ac | 5 | 1 | 4 | 0 | 20% | 10 | tag r12 | old (cit 4, prefix 0) | after |
| 103 | 12-06 02:21 | 281d468e175746ff8ae5b35e8026eb91 | 095d660584d34ab18d7be94ebcadfb47 | 29 | 11 | 18 | 0 | 38% | 11 | untagged | old (cit 0, prefix 0) | after |
| 104 | 12-06 02:25 | d823f6e90479489ab9ad32c9a2be1b16 | 49911b6f81bb442d96b8241233177f25 | 8 | 1 | 7 | 0 | 12% | 11 | untagged | old (cit 0, prefix 0) | after |
| 105 | 12-06 02:27 | 6d7db44fc33c493893c4552cfc7ed597 | e66b319481334a5c8f95b5eeeb6298fb | 8 | 1 | 7 | 0 | 12% | 11 | untagged | old (cit 0, prefix 0) | after |
| 106 | 12-06 02:28 | bd9cb275044b49c5b8bd32996f60302f | 0dac0d1a3fe940ff9336efd820003211 | 8 | 1 | 7 | 0 | 12% | 11 | untagged | old (cit 0, prefix 0) | after |
| 107 | 12-06 02:31 | 0634c8a2141644eabdfe41beb37e38d6 | 38a423d105c04666a8022dde3a3cc1b7 | 8 | 1 | 7 | 0 | 12% | 11 | untagged | old (cit 0, prefix 0) | after |
| 108 | 12-06 02:38 | 184fb17647304082a567e752982c40c4 | 11ddfcd41f24416f8a679cad6cbe52e1 | 8 | 1 | 7 | 0 | 12% | 11 | untagged | old (cit 0, prefix 0) | after |
| 109 | 12-06 12:17 | 0d9edee2b9da48c09ed7bbe0b6493610 | b6c9329d76184b96a0c644c0a78086de | 29 | 12 | 16 | 1 | 41% | 11 | untagged | old (cit 0, prefix 0) | after |
| 110 | 12-06 12:17 | bd1d8315c52d424ca2c6b4892af919e0 | 8d004e13e03b4b2ebaa5de1d396b2846 | 30 | 12 | 17 | 1 | 40% | 11 | untagged | old (cit 0, prefix 0) | after |
| 111 | 12-06 12:24 | a2bd1e4992294cec80ae79c0ef8d91b1 | 1f5f8fa4392e414cb566ae707cc4e723 | 30 | 15 | 14 | 1 | 50% | 11 | untagged | old (cit 0, prefix 0) | after |
| 112 | 12-06 16:03 | 45542a3cd1bd4142812bed24fac5fcb3 | 56e190a9c620485baca2e79c3f8b5973 | 26 | 4 | 22 | 0 | 15% | 10 | tag terra2 (Terra, old harness) | old (cit 21, prefix 0) | after |
| 113 | 12-06 16:10 | c087f2bb466c4f998e5d3a46c7165d7b | 9e2f3405389147598e640c226ea0bfb8 | 26 | 21 | 5 | 0 | 81% | 10 | tag terra4 (Terra) | corrected | after |
| 114 | 12-06 16:24 | 36106ce41f7d40628bbe120148e8b33c | 966bddeba95147578e85b02dda3d741f | 7 | 1 | 6 | 0 | 14% | 11 | untagged | old (cit 0, prefix 0) | after |
| 115 | 12-06 16:26 | dc81bf81fc9742b6ab4eb95434b783cf | 464f302edee341cfbf89cdb608739660 | 7 | 5 | 2 | 0 | 71% | 11 | untagged | old (cit 0, prefix 0) | after |
| 116 | 12-06 16:31 | a55a9883d37845a3a765bdd0a8d84d66 | a59bc95a37a14b5986ff6dd11e8bc6d0 | 7 | 4 | 3 | 0 | 57% | 10 | untagged | corrected | after |
| 117 | 12-06 16:50 | 30fe069a46d743ddade73fbc3789401c | 954ca42bbf5742da9faaaabe01a63cfb | 26 | 13 | 13 | 0 | 50% | 10 | tag nano4 (nano) | corrected | after |
| 118 | 12-06 17:23 | 0c93addd020d4be38b11b6745d2f5059 | 3d6c904009cc44e79250ae8c39a6431c | 27 | 13 | 14 | 0 | 48% | 11 | untagged | old (cit 0, prefix 0) | after |
| 119 | 12-06 17:23 | 357887f1fa474817b58117d040fff733 | 74fa7460ea47434f9faa8dae22b52aac | 27 | 15 | 12 | 0 | 56% | 11 | untagged | old (cit 0, prefix 0) | after |
| 120 | 12-06 17:25 | b8044c6924b74ad4a303e0739daf43b4 | d799b4ba059848de91b78a47e1030010 | 27 | 15 | 12 | 0 | 56% | 11 | untagged | old (cit 0, prefix 0) | after |
| 121 | 12-06 17:25 | 5fcdfe3c103f4025a2e15d3618779352 | cdd83f3788a54e1da5110ca18fbf397f | 27 | 16 | 11 | 0 | 59% | 11 | untagged | old (cit 0, prefix 0) | after |
| 122 | 12-06 17:38 | 5100f0d0254748d1aed537f0039b45f5 | 4a1e5afacef24f86b7e2b670880ec1af | 26 | 19 | 7 | 0 | 73% | 10 | tag luna4 (Luna) | corrected | after |

## Evidence and source

* Retrieved on 2026-12-06 from the Foundry project listed above; id files in
  `/tmp/ids_*.txt`; capture files in `/tmp/live2773r16/`; scoring and
  harness scripts `/tmp/runeval4.sh`, `/tmp/summ.py` and `/tmp/mkcand4.py`.
  These are working files outside the repository and may be cleaned up.
* [Issue 2773 live round 4](./2026-12-04-issue-2773-live-r4.md) for r1b and
  its kinds, [page embeddings (#2829)](./2026-12-05-issue-2829-page-embeddings.md)
  for the rollout, and the model selection note for the corrected runs.
