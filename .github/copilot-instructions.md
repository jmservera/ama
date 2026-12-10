---
description: "Repository guidance for AMA research, executable development and web work"
applyTo: "**"
---

# AMA Repository Instructions

## Repository Purpose and Structure

This repository combines Markdown research documentation with the executable
Zava Forward demonstrator, infrastructure and supporting tools.

* `docs/` is the canonical location for project documentation.
  `docs/case_study_48_original.md` preserves the initial problem specification,
  while `docs/case_study_48_addendum.md` evolves as research adds, validates,
  refines, or invalidates assumptions. Always read both documents to start
  working on the project.
* `docs/reference/` is the project knowledge base, the second brain for
  agents and people. Read its index, `docs/reference/README.md`, at the start
  of every task to find the relevant files, and read
  `docs/reference/memory.md` for the owner's context and preferences.
  * `docs/reference/regulatory/` holds dated local copies of legislation,
    regulatory standards, government policy, guidance, funding material and
    standards-body information, grouped by topic. Read
    `docs/reference/regulatory/README.md` before using these sources.
  * `docs/reference/research/` holds cited research syntheses.
    `research/sector/housing-association-primer.md` explains what a UK
    housing association is. Read it to understand the customer.
  * `docs/reference/method/` holds AMA training material and reusable
    prompts.
  * `docs/reference/resources/` holds curated pointers to internal and
    external resources, such as the Microsoft Industry Hub, with retrieved
    findings. Internal Microsoft content can be retrieved with WorkIQ.
  * `docs/reference/log.md` is the append-only change log for the knowledge
    base.
* `docs/presentations/` holds the final, validated presentation decks. Deck
  working files (content YAML, research, validation images and change logs)
  use ignored scratch under `.copilot-tracking/ppt/{YYYY-MM-DD}/{deck-name}/`.
  Keep authoring/review working records in ignored scratch, following the
  summary-first tracking retention policy below. After a deck
  passes validation, copy the generated PPTX from its `slide-deck/` folder to
  `docs/presentations/{deck-name}.pptx` as the delivery copy, replacing the
  previous version of the same deck, and list it in the index. Use the
  `ama-mentor-deck` skill in `.github/skills/ama-mentor-deck/` to create,
  update, review or republish the mentor progress review deck.
* `support/` is the owner's private working area and is not part of the
  knowledge base. `tools/cohort.md` identifies colleagues who may be able
  to help with particular technical areas.
* `.github/agents/company-*` are the role agents for interrogating the
  problem from different Zava North Homes perspectives.
  Their shared evidence base is
  `docs/reference/research/company/company-profile-research.md`.
* `.github/agents/ama-*` are AMA helper agents with knowledge extracted from the AMA trainings.
* `src/` holds the migrated Zava Forward projects (`core`, `agents`, `api`, `orchestrator`, `importer`), each with its
  README; the legacy directories were retired at owner-approved cut-over on
  2026-10-27 (archive `v0.21.0`, see `README.md`); `infra/` contains
  Bicep and initialization helpers; `tools/` contains migration and authoring
  tools. Their READMEs define current commands and evidence boundaries.

Install the `src/<project>` distributions with pip before running application or
infra scripts; do not add `PYTHONPATH=mvp` workarounds. Image context is `src/`
(`docker build -f src/api/Dockerfile src`), not the repository or project folder.
Working data follows `ZF_DATA`, default `~/.zava-forward/data/zavaforward.json`;
never read private datasets as part of a code-path migration. Keep the existing
workflow/check names until a deliberate post-cut-over branch-protection update.

There is no repository-wide documentation build or lint command. Validate
documentation with Markdown/link review and the Git diff. Executable changes
also require the relevant existing tests: for example, from `src/api`,
`PYTHONPATH=src:tests:../core/src:../agents/src:../core/tests:../agents/tests python3 -m unittest discover -s tests -q`
(or from the repository root, include `src/api/tests` on `PYTHONPATH` alongside
`src/core/tests` and `src/agents/tests` so cross-test helper imports resolve); migration regressions
use `python3 tools/rename-zava-tests.py` from the repository root. Match
`.github/workflows/src-ci.yml` locally before pushing by running bare
`python3 -m mypy` inside each modified `src/<project>` directory (for `src/api`,
`PYTHONPATH=../core/src:../agents/src python3 -m mypy`), running
`python3 -m ruff format --isolated --line-length 100 --check` on modified
`infra/` Python files in addition to `python3 -m ruff check`, updating the
recipe SHA-256 in
`docs/reference/research/retrofit-synthetic-data/scenario-manifest.json` (and
running `test_scenario_manifest.py` and `test_needs_inventory.py`) whenever a
workbench browser-check script under `src/api/checks/` changes, and running
`src/api/tests/test_accessibility_baseline.py` and
`src/api/tests/test_content_standard.py` whenever web UI files under
`src/api/src/zava_forward/api/web/` change. Use the
component guides and existing workflows rather than infer that no tests exist.

Gate economy (owner decision D6, 2026-11-21): hosted CI is the per-PR gate
for the focused tier. Run the full local gate only at integration points
(wave end, release, infrastructure, SQL or security stack tip), once per tip,
and do not pause merges, publication or parallel work while it runs.

Validation follows two tiers (owner decision D4, 2026-11-01, refined by issue
#1294). During development run the relevant targeted local tests. Small
issues, non-gate tooling and documentation-only candidates take the focused tier: run
the planned relevant local checks (for example documentation link and diff
review, the affected unit tests, and any local-only check that the change
touches, such as the employee-chat browser harness) and read the applicable
hosted CI for the exact head. A blanket `python3 tools/rpi-checks.py --changed`
run is optional there and never replaces a planned check. The
[complete local gate](../src/README.md#local-rpi-gate) and a verified external
full receipt are required for big features, releases, infrastructure,
deployment, SQL and security-sensitive changes; size alone cannot downgrade
them. Workflow, gate-tool, dependency-manifest and Dockerfile edits are
classified by their actual impact, not by file name: they take the full tier
when they change permissions, pinned actions or images, packages, secrets,
deployment, a security control or gate semantics, or when the impact is
unresolved, and are never assumed safe. Record the classification and its
basis. A mixed change takes the strictest applicable tier, and doubt takes the
full tier. A partial or `--changed` receipt never satisfies the full
tier. Independent exact-head review, human approvals and applicable hosted CI
remain required for every tier. An absent, path-filtered, skipped or
unobserved hosted workflow is not a successful check: state what ran and what
did not, and keep any local-only coverage as a direct local check. The
[guide](../src/README.md#hosted-ci-versus-local-gate-coverage-issue-1294)
holds the coverage comparison and examples.

Owner exception (2026-12-10): apply the
[demo-only quick-fix exception](../src/README.md#demo-only-quick-fix-exception)
when the owner explicitly approves it for a named fix and synthetic demo
target. For that deployment only, it takes precedence over the full local
gate, verified full receipt and full-gate-only prerequisite publication blocks
below. Follow its approval, targeted-check, evidence, smoke and rollback
requirements. It grants no standing deployment authority and no production
exception; other review, hosted CI, security and human approval gates remain.

For the complete gate: finish the RPI Review, commit the implementation, then run
`python3 tools/rpi-checks.py --all --base <reviewed-main-sha>
--out <new-external-directory>`. Keep the final receipt external and verify it
with `--verify-receipt <receipt.json> --base <current-origin-main-sha>` immediately
before push and independent exact-head assessment. Fetch main first. Any later
commit, correction, rebase, source/base/tool/image change or dirty/untracked/
ignored input invalidates the gate. Committed receipt copies are historical.
Preserve original critique/Review outcomes and require independent review;
passing local checks do not satisfy human or hosted approval gates. Missing
SQL/browser/scanner prerequisites block publication without a cloud fallback,
skip token, fabricated status or protection change.

For generated-output storage and any cleanup, follow the
[tracking retention policy](../docs/reference/method/tracking-retention-policy.md).
`.copilot-tracking/` is ignored scratch, not the published evidence store.
Keep working RPI records, reviews, logs, receipts, snapshots and intermediate
attempts there or in their approved external artifact store. Do not copy or
commit them into `docs/reference/research/reports/` as a routine delivery step.
Promote only useful summaries and important future context under the policy's
admission rule. This changes storage, not validation or approval requirements;
it grants no authority to delete or move existing records.

## Web Development Guidance

Apply this guidance to web implementation, design, redesign, styling and review.
Backend-only, data-only and infrastructure-only work is exempt; for mixed tasks,
apply it only to the web portion without changing other testing requirements.

* Before implementation, design, redesign or styling, select relevant installed
  skills from the [skill collection](../.agents/skills/) by task description and
  read their full applicable SKILL.md bodies. Do not load every skill; load
  supporting resources only as needed by the selected workflow.
* Default to [current design-taste-frontend](../.agents/skills/design-taste-frontend/SKILL.md)
  for public pages, not dashboards or app screens. Use
  [v1](../.agents/skills/design-taste-frontend-v1/SKILL.md) or
  [experimental](../.agents/skills/design-taste-frontend-v2-experimental/SKILL.md)
  only on explicit request or for a stated compatibility need, not as fallback.
  Select specialized brand, image, mobile, Stitch or style skills only as relevant.
* For existing-app design improvements, use the relevant
  [redesign skill](../.agents/skills/redesign-existing-projects/SKILL.md).
  Preserve the owner-selected Fluent 2 [design system](../docs/reference/research/ux/design-system.md),
  [WCAG baseline](../docs/reference/research/ux/wcag-conformance-baseline.md) and
  [plain-language content standard](../docs/reference/research/ux/content-standard.md)
  over generic aesthetics. Retain native semantics, non-colour status signals,
  reduced motion, manual paths and human/resident approval boundaries. Skills do
  not authorize unrelated visual overhauls or framework swaps; partial Fluent
  adoption and engineering checks do not establish accessibility acceptance.
* Before web edits, load [web-design-guidelines](skills/web-design-guidelines/SKILL.md)
  and fetch its current source so the rules guide implementation. Refresh before
  each review, then read and review changed web files against all fetched rules;
  follow the source's reporting format with `file:line` findings.
* For standalone UI, accessibility or UX reviews, use supplied files/patterns or
  ask for missing scope. Do not silently audit the whole repository.
* Disclose missing skills, failed or partial source retrieval and unavailable or
  unperformed checks. Distinguish completed work from blocked validation; do not
  claim a fresh complete review or conformance without the required evidence.

## Branch and Pull Request Workflow

Make all new work on a topic branch and bring it into `main` through a pull
request. Do not commit or push directly to `main`.

* Before changing files, check `git status --short` and
  `git branch --show-current`, then identify any known upstream branch or PR
  lifecycle and the proposed work's relationship and dependency. Honour an
  explicit owner branch/base direction within the safeguards below; otherwise
  select by coherent workstream, not by a new message, document type or phase:

  | Situation | Branch decision |
  | --- | --- |
  | No file change, such as a question or explanation | Do not create a branch. |
  | Known active branch or open PR matches the continuing research, design, PRD, implementation or review workstream | Reuse it by default. Do not routinely ask before continuing a coherent iteration. |
  | Related work needs independently reviewable isolation or carries material risk or breaking change | Create a child branch from the current topic to preserve unmerged ancestry; use a separate worktree when parallel or isolated working copies are needed. |
  | On `main` with no matching active topic, unrelated work, work whose prior branch has merged, or an explicit request for a fresh main-based branch | Fetch and create a branch from the latest `origin/main` named `{type}/{short-description}`, where `{type}` is the Conventional Commit type, for example `docs/retrofit-funding-update` or `feat/rubric-gate-context`. |

  For a closed-but-unmerged branch or PR, a detached or unknown branch, or an
  ambiguous relationship or dependency, pause and ask the owner for the
  smallest clarification needed. Branch selection uses read-only inspection;
  it does not authorize discarding, stashing, committing or moving existing
  work, rewriting history, reopening or merging a PR, deleting a branch, or
  writing to a remote. Create/switch the selected branch only after this
  decision and the dirty-worktree safeguard below.
* When uncommitted changes already exist, do not discard, stash, commit or
  move them without the owner's confirmation. Ask whether to carry them onto
  the new branch or to isolate the new work in a separate `git worktree`.
* Before committing, resolve the authenticated GitHub account with
  `gh api user` and construct its privacy-safe email as
  `{id}+{login}@users.noreply.github.com` using the returned `id` and `login`.
  Configure that address with repository-local `git config --local user.email`
  and use it for both author and committer. Do not hardcode a user's email in
  these instructions, use a private email or change global Git configuration.
  If GitHub rejects a push for email privacy, do not disable privacy protection;
  obtain the owner's permission before amending an existing commit.
* Commit following the commit message conventions, push the branch and open
  a pull request with `gh pr create`. Target `main` for an independent branch;
  target the parent topic for deliberate stacked work, declaring the dependency
  in the pull request. After the parent merges, re-evaluate and retarget the
  child as needed; never silently rebase, force-push, rewrite or merge work
  merely to manage branch lineage. Describe the change, the evidence or
  sources used and the validation performed.
* Let the pull request checks run before merge (`Source projects CI` runs on
  pull requests to any branch, whereas the rubric scoring workflow runs only on
  pull requests and pushes targeting `main`, so stacked child pull requests
  validate in `Source projects CI` without triggering rubric scoring). Address
  review feedback with further commits on the same branch.
* Link each pull request to the issues it delivers. Use `Closes #N` only when
  the PR's reviewed evidence proves every acceptance criterion of that issue,
  and `Refs #N` with the unmet criteria otherwise; never use a closing keyword,
  even negated, for an unmet issue. After merge, tick the proven criteria and
  close issues whose criteria are all proven, so the open-issue count reflects
  delivered work.
* Leave the merge decision to the owner. Do not merge, force-push or rewrite
  `main` history unless the owner asks.

## Knowledge Base Conventions

Keep `docs/reference/` current so knowledge compounds across sessions instead
of being rediscovered.

* Start from the index and open only the files the task needs. Search large
  regulatory snapshots for the relevant provision instead of reading them end
  to end.
* Treat regulatory snapshots as immutable. Record a newer retrieval as a
  reviewed update in the regulatory register.
* Integrate new findings into the existing synthesis or project document.
  Create a new page only when no existing page can hold the topic, and follow
  the placement rules in the index.
* Retain a concise summary only when a verified finding, decision, constraint
  or unresolved risk will help future work. Prefer the existing synthesis;
  add nothing when there is no useful new context.
* Keep execution history in ignored tracking, not the knowledge base. A task,
  RPI loop, review, PR, deployment or deck run does not by itself justify a
  reports folder or copied artifacts. Retain a named evidence file elsewhere
  only for a specific owner request or explicit external requirement; follow
  the tracking retention policy, not a blanket "preserve all evidence" rule.
* When a knowledge base file is added, moved, retired or materially changed,
  update the index and append an entry to `docs/reference/log.md`. Never
  rewrite earlier log entries.
* Update `docs/reference/memory.md` only when the owner asks. Memory is
  context, not evidence.
* Flag contradictions between sources and syntheses rather than silently
  resolving them.
* Use relative links between knowledge base files and fix every link a move
  breaks.

## Problem Specification Conventions

Preserve `docs/case_study_48_original.md` unchanged. Extend
`docs/case_study_48_addendum.md` in place as research progresses. Do not create
additional case studies unless the project scope explicitly expands.

* Preserve the current problem framing: business challenge, transformation
  objective, agentic architecture, governance constraints, expected outcomes,
  timing, and business case.
* Integrate research findings into the relevant section instead of appending an
  unrelated running log. Add a focused section only when the existing structure
  cannot represent the new material clearly.
* Keep assumptions, proposals, validated findings, and observed outcomes
  distinguishable. Do not convert a forecast or research hypothesis into a
  statement of fact.
* Describe each agent's end-to-end responsibility and autonomy level. Make human
  approval, resident consent, regulatory controls, and safety constraints
  explicit wherever an agent drafts, recommends, acts, or flags.
* Attach concrete dates to regulatory claims and distinguish requirements
  already in force from consultations and future phases.
* Update the frontmatter `ms.date` using ISO `YYYY-MM-DD` whenever the
  specification changes materially.
* Keep business value and success measures quantitative when evidence supports
  them. Preserve uncertainty when figures remain estimates.

## Legal and Regulatory Evidence Conventions

Treat local regulatory documents as evidence snapshots, not a self-updating
source of legal truth.

* Classify each claim as legislation, regulatory standard, official guidance,
  final policy, consultation material, funding condition, technical standard
  or internal interpretation.
* Use the authority hierarchy and current-use status in
  `docs/reference/regulatory/README.md`. Do not use historical or superseded
  material as an operational rule.
* Cite the local source, relevant provision or section, source date and
  retrieval date for every material regulatory claim.
* Check the linked official source for amendments, commencement, replacement
  or withdrawal before a consequential design, approval, release or external
  submission. Record the check rather than claiming a local copy is current.
* Keep legal interpretation and activation of operational rules under named
  human legal, compliance or professional approval. Agents may retrieve,
  compare, summarise and flag changes, but must not decide that a duty is
  satisfied or silently update a live control.
* Record detected changes as review items with affected requirements,
  decisions, user journeys, rules, tests and evidence. Preserve prior versions
  and the effective dates of approved changes.
* Assess change likelihood as `High`, `Medium` or `Low`, and apply the review
  cadence in the reference register. Increase review frequency around announced
  commencement dates, consultations, scheme changes and standards revisions.
* Design every control to reduce avoidable effort and delay for employees,
  residents, contractors and public officials without weakening safety,
  accessibility, privacy, redress, professional judgement or resident choice.
* Prefer official legislation data, publication metadata and alerts for change
  detection. Web scraping may support discovery, but scraped content remains
  unverified until provenance, completeness and differences are reviewed.

## Cohort Reference Conventions

Use `tools/cohort.md` only when the owner asks who could answer questions or
contribute expertise. It is private owner material outside the knowledge base:

* Separate suggested subject-matter areas from the evidence used to infer them.
* Use `High`, `Medium`, or `Limited` confidence only as a measure of evidence
  strength, never as a rating of a person's proficiency or performance.
* Prefer self-declared expertise and explicit delivery ownership over indirect
  profile or activity signals.
* Mark narrow or indirect inferences as provisional and request confirmation
  from the person concerned.
* Frame the map as a help-routing reference, not an assessment of colleagues.
* Preserve the human-validation request when changing suggested expertise.
* Use the smallest relevant set of contacts for a research question. Do not
  infer that an entry grants availability, ownership, or endorsement.

## Company Profile Agent Conventions

Treat the company-role agents as research instruments, not simulated employees
with privileged knowledge.

* Keep every response anchored to `docs/case_study_48_original.md`,
  `docs/case_study_48_addendum.md` and
  `docs/reference/research/company/company-profile-research.md`.
* Label information as a case-study fact, sector-informed hypothesis, or
  unknown company detail. Never turn a comparator's practice into a fact about
  Zava North Homes.
* Ask one focused question at a time when eliciting missing information.
* Stay within the role's decision rights and identify handoffs when another
  profile owns the answer.
* Preserve resident consent, legal review, professional judgement, and formal
  approval boundaries. A role profile must not imply authority to override
  them.
* Propose wording for the problem specification only after separating evidence
  from assumptions.

## Markdown Style

* Preserve the heading hierarchy and table style already used by the target
  file.
* Use YAML frontmatter for new Markdown files. Do not add an H1 when the
  frontmatter contains `title`.
* Use `*` for unordered lists in new content.
* Use fenced code blocks with a language identifier when code examples are
  necessary.
* Use plain ASCII punctuation unless names or source material require Unicode.
* Avoid em dashes and bolded-prefix list items.
* Keep claims concise, specific, and traceable to the evidence available in the
  repository or supplied with the task. Do not invent customer facts,
  regulations, metrics, dates, or evidence.
