---
title: Zava Forward source projects
description: Index of the isolated src projects, the dependency rule, local commands and image properties defined by ADR 0006
author: AMA programme
ms.date: 2026-12-10
ms.topic: reference
---

The projects began as skeletons in issue #290 (ADR 0006 phase 1). The
move-not-copy migration in #199 completed M1-M6: core/domain/storage modules
and synthetic tools moved to `core`, assistant evaluation to `agents`, HTTP,
auth and web assets to `api`, jobs to `orchestrator`, and import fixtures to
`importer`. Tests and evals belong to their owning project outside the package.
M6 split the former README into the per-project guides
([api](./api/README.md), [core](./core/README.md), [agents](./agents/README.md),
[orchestrator](./orchestrator/README.md), [importer](./importer/README.md)),
preserving their dated evidence sections.

The owner signed off #201 on 2026-10-27. The remaining `mvp/` pointer is now
retired; `prototype/` was already absent. Archive `v0.21.0` and the owner-only
tag push command are recorded in the [repository README](../README.md#source-cut-over-archive).
The decision record is [ADR 0006](../docs/adrs/0006-src-layout-and-cutover.md).

## Projects

| Project | Distribution | Import root | Image | Provisional core extras |
| --- | --- | --- | --- | --- |
| [core](./core/) | `zava-forward-core` | `zava_forward.core` | none | declares `sql` and `blob` |
| [api](./api/) | `zava-forward-api` | `zava_forward.api` | [Dockerfile](./api/Dockerfile) | `sql` |
| [agents](./agents/) | `zava-forward-agents` | `zava_forward.agents` | [Dockerfile](./agents/Dockerfile) | none |
| [orchestrator](./orchestrator/) | `zava-forward-orchestrator` | `zava_forward.orchestrator` | [Dockerfile](./orchestrator/Dockerfile) | `sql`, `blob` |
| [importer](./importer/) | `zava-forward-import` | `zava_forward.importer` | [Dockerfile](./importer/Dockerfile) | `blob` |

`zava_forward` is a PEP 420 namespace: there is no `__init__.py` at that level, so the five distributions install side by side. The extras column is provisional and is reassessed as modules move; the `agents` image must never install `core[sql]`, `core[blob]` or any SQL or blob client (ADR 0001 identity).

## Dependency rule

The #213 offline [source-change job](./orchestrator/README.md#offline-source-change-job-213)
uses the shared [monitor and owner-review contract](./core/README.md#source-change-monitoring-and-review-213).
No API endpoint, deployment, live scraping or legal approval is added.

* `api`, `agents`, `orchestrator` and `importer` may import `core`.
* `api` may also import `agents` until #144 deploys `agents` as its own workload.
* No project imports `api`, and `core` imports no workload.

Each project has `tests/test_dependency_rule.py`, which parses every source and test file and fails on a forbidden `zava_forward.<project>` import.

## Commands

Run from a project folder (for example `src/agents`), in a virtual environment, with pip only:

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -e ../core -e ".[dev]"        # api also needs -e ../agents; core needs neither
python -m unittest discover -s tests -v
ruff check . && ruff format --check . && mypy
```

Regenerate hashed requirements with `pip-compile --generate-hashes --no-emit-index-url --no-emit-trusted-host --output-file=requirements.txt requirements.in`. Pins are never loosened. `build-requirements.txt` holds the hashed build tools used only in the image build stage.

### Local RPI gate

Owner policy (2026-10-27, refined by issue #1294): during development run the
relevant targeted tests. Small issues, tooling and documentation-only changes
use the planned relevant local checks plus the applicable hosted CI, without a
blanket `rpi-checks.py --changed` run. Big features, releases, infrastructure,
deployment, SQL and security-sensitive changes require the complete gate; size
alone cannot downgrade them, mixed changes take the strictest applicable tier and doubt
takes the full tier. Workflow, gate-tool, dependency-manifest and Dockerfile
edits are classified by what they actually change, never by file name alone
and never as categorically safe (see the
[classification rule](#hosted-ci-versus-local-gate-coverage-issue-1294)).
The owner may approve the [demo-only quick-fix exception](#demo-only-quick-fix-exception)
below. Otherwise these requirements apply without exception.
Do not treat a partial receipt as full-tier evidence. For the full tier,
finish implementation
and the original RPI Review, commit the candidate, then run
from the repository root with Python 3.12, Node, Docker, Azure CLI/offline Bicep,
actionlint, ShellCheck and Trivy 0.76.0 available on PATH.

Keep working RPI records in ignored tracking under the
[summary-first retention policy](../docs/reference/method/tracking-retention-policy.md);
the gate does not require copying them into the knowledge base. Run:

```bash
git fetch origin main
BASE_SHA=$(git rev-parse origin/main)
python3 tools/rpi-checks.py --all --jobs 3 --base "$BASE_SHA" --out /tmp/rpi-ISSUE-final
python3 tools/rpi-checks.py --verify-receipt /tmp/rpi-ISSUE-final/receipt.json --base "$BASE_SHA"
```

The gate isolates HOME and Docker configuration. To use an existing local
rootless daemon, explicitly set `DOCKER_HOST` to its absolute Unix socket
(for example `export DOCKER_HOST=unix:///run/user/1000/docker.sock`) for both
execution and receipt verification. Otherwise it uses
`unix:///var/run/docker.sock`. Remote TCP/SSH endpoints and malformed values
are rejected, without fallback. Docker contexts and registry credentials are
not inherited. The endpoint is part of receipt tool identity; changing it
requires a new run. No daemon or socket permissions are changed.

Selections containing browser checks require the resolved absolute `--out`
pathname to be at most 58 filesystem-encoded bytes on Linux. The runner sets
`TMPDIR` to `<output>/tmp` (at most 62 bytes), and Chromium appends
`/org.chromium.Chromium.XXXXXX/SingletonSocket` (45 bytes) within the 107-byte
Unix socket pathname limit. Overlong paths are rejected before tool probes,
output creation or heavy-lock admission, including resume. Use a short new
external directory such as `/tmp/rpi-608-final`; changing the caller's `TMPDIR`
does not help because the runner overrides it. Symlink aliases are resolved
before measuring and non-ASCII characters may use multiple filesystem bytes.
Browser-free changed selections do not impose this bound. Existing external
output ownership, cleanup and receipt verification requirements still apply.

The runner writes its bytecode policy (a `.pth` that sets `sys.dont_write_bytecode`) into the
API environment when it creates it, before API test discovery. Harness servers scrub their
environment, so without it they would write `__pycache__` into the owned source snapshot and
the dirty-snapshot guard would then retain it (issue 1215).

For small issues, the optional conservative changed-path aid maps the committed
`base...HEAD` diff to checks and transitive prerequisites. It is not the default
and does not replace planned targeted checks. Unknown paths fall
back to the full matrix; inspect the selection before execution when full work
is not authorized. Documentation selects static checks plus their namespace
bootstrap; runner/tests also select focused tooling lint/types. Runtime/build
inputs select consumer images, and store/schema/SQL inputs select real SQL.
Core/API dependency manifests also select their real SQL consumer. API extra
suites run after selected browser/SQL environment mutations. Worker capacity
intersects effective cgroup-v2 membership and all visible limiting ancestors;
unresolvable membership fails closed.
All selected checks retain their original contracts.

```bash
git fetch origin main
BASE_SHA=$(git rev-parse origin/main)
python3 tools/rpi-checks.py --changed --jobs 3 --base "$BASE_SHA" --out /tmp/rpi-ISSUE-fast
python3 tools/rpi-checks.py --verify-receipt /tmp/rpi-ISSUE-fast/receipt.json \
  --required-scope partial --base "$BASE_SHA"
```

Only after a run that failed, resume that receipt at the same clean commit with
the base recorded in the failed receipt (not a freshly fetched `origin/main`):

```bash
python3 tools/rpi-checks.py --resume /tmp/rpi-ISSUE-fast/receipt.json \
  --jobs 3 --base "$FAILED_RECEIPT_BASE_SHA" --out /tmp/rpi-ISSUE-retry
```

Resume is only for a failed receipt at the exact same clean commit/base and
tool identity, not for a fix committed afterward. It verifies successful
parent groups in their original external directories and reruns failed/unrun
groups through trusted dispatch, with fresh prerequisite setup where needed.
Keep all parent directories, logs, environments and images unchanged. A new
attempt records the parent receipt hash; prior adverse evidence is immutable.
Missing checkpoints, changed evidence or failed cleanup block resume.
Schema-4 receipts bind their full/partial scope and recomputed path selection.
Verification defaults to requiring full coverage; `--required-scope partial`
explicitly accepts partial coverage and never upgrades it to a full claim.
Measured wall-clock times for the speed controls are not yet recorded; see
[gate speed controls](#gate-speed-controls-issue-470).

#### Demo-only quick-fix exception

Owner decision (2026-12-10): the owner may explicitly waive or defer the
complete Local RPI gate and its verified full receipt for a specific quick fix
deployed to the synthetic demo environment. This includes fixes whose
deployment or affected code would normally require the full tier. The demo is
not production; this exception never applies to production, real resident data
or a claim of production readiness.

* Obtain explicit owner approval for the named fix and demo deployment target.
  A request for speed, standing demo access or this policy alone is not approval.
  Approval covers that candidate and deployment only; a changed candidate or
  another target needs renewed approval.
* Before deployment, record the approval and reason, source commit, exact demo
  resource, checks waived or deferred, remaining risks and the last known-good
  revision or image for rollback. Keep the record with the task's retained
  evidence and link it from the PR when available. Name an owner and follow-up
  checkpoint for any deferred validation.
* Run relevant targeted regression tests and the affected lint/type checks.
  Record actual results, including failures, skips and unavailable checks.
  This exception waives only the complete local gate and full-receipt
  requirement, not those targeted checks, independent review, applicable
  hosted CI, branch protection or approval to push, merge or deploy.
* After deployment, verify demo health and the changed behaviour. Roll back to
  the recorded known-good revision or image if those checks fail; retain the
  deployment result, smoke evidence and any rollback outcome.

Under this approval, an unrun full gate or missing full-gate-only prerequisite
does not block the named demo deployment. Report "demo-only owner override;
full local gate not run" rather than a passing gate or a full receipt. Keep
existing adverse evidence. The runner and receipt verifier remain unchanged:
do not fabricate a receipt, relabel partial coverage or disable a security
control. Legal, privacy, resident consent and professional approval boundaries
remain in force. Without explicit approval, use the normal gate policy.

#### Hosted CI versus local gate coverage (issue #1294)

Facts verified from the workflows and runner on 2026-11-08 and, for the retained
sensor suite (merged from main, #1299), on 2026-11-09. Re-verify them from
the files before relying on them; they are not self-updating.

* Triggers: Source projects CI (`src-ci.yml`) is the only pull request source
  workflow and runs only when the diff touches its path filter (`src/**`,
  `infra/**`, listed tools and their tests, listed workflows and a few
  synthetic-data and UX paths). A PR that changes only other documentation,
  `.github/copilot-instructions.md`, agent files or `.copilot-tracking/` may
  have no Source CI run at all. The former `mvp-ci.yml` and `mvp-validation.yml`
  were removed (issue #202). The infrastructure what-if runs after Source projects CI and
  only when `infra/` changed and its repository variable enables it. The rubric
  workflow ignores only `.copilot-tracking/**`.
* Selection: `tools/ci-affected.py` selects projects, `namespace` and `mssql`
  from the diff and selects everything on doubt. Project install, unit, lint,
  type and browser steps run only for selected projects (`matrix.run`), after
  the `image-paths` job. A change whose paths are all markdown directly in
  `src/` or under a known project directory (for example only `src/README.md`)
  starts Source CI but selects no project, so the `src-*` matrix jobs start
  with every step skipped and report success without running tests, and
  namespace and mssql are skipped. Selection widens to every project, namespace
  and mssql when the diff also has a non-`src/` path other than the
  namespace-only tools (`tools/rpi-checks.py`, `tools/install-actionlint.py`,
  their tests and `tools/rename-zava*`; for example `docs/`,
  `.copilot-tracking/`, `tools/ci-affected.py` or `tools/backlog-sync.py`
  select everything), an unknown `src/`
  directory or a dependency manifest. The `src-no-working-data` guard has no
  selection condition and runs whenever Source CI starts. Hosted results are
  inferred from the workflow and selector files, not observed. Local `--changed` treats `*.md`, `docs/`,
  `.copilot-tracking/` and `support/` as inert but still selects `preflight`,
  `static` and `namespace`.
* Local-only: the employee-chat browser harness
  (`checks.employee_chat_browser_check`, run by the runner and directly) with its
  complete acceptance contract (below); exact-count, zero-skip, named-test
  verification of the chat-panel selector; the
  `test_assistant_release.MssqlUnleasedRevocation` SQL selector and the named
  SQL chat tests that must report `ok`; the retained sensor analysis suite
  (`test_sensor_analysis_mssql` with `ZF_SENSOR_MSSQL=1`, run in the local SQL
  group after the store and assistant selectors, exactly the pinned
  `SENSOR_MSSQL_REQUIRED_TESTS` with zero skips; the hosted `mssql` job does not
  run it, and `project-core` discovery tolerates its opt-in skips on the
  expectation that the SQL group runs them, so a selection that includes
  `project-core` without `mssql` must run the sensor suite directly when the
  change touches it; local `--changed` selects `mssql` for non-inert
  core paths containing `sensor` and for the listed
  `SENSOR_MSSQL_DIRECT_DEPENDENCIES`, so a sensor-named Markdown file selects
  nothing extra); the other opt-in classes that discovery tolerates only as
  exact per-group `DISCOVERY_SKIPS` pairs, each with a required zero-skip,
  at-least-one-`ok` execution: the staff intake, live receiver and sensor draft
  SQL classes (`SQL_OPT_IN_CLASSES`, one more local SQL group step), the
  Chromium and axe staff intake browser classes (browser group, `ZF_BROWSER_TESTS=1`
  and `ZF_STAFF_INTAKE_BROWSER=1` with the pinned `ZF_AXE_PATH`) and the
  public simulation startup tests (image-api group, `ZF_API_IMAGE` set to the
  built tag; the `infra` group tolerates only its four exact skips). Local
  `--changed` selects `mssql`, `browser` or `image-api` for their test modules
  and for infra Bicep paths; workflow-hash drift, ShellCheck and
  Trivy database identity probes; fresh-image, shard fail-closed and clean
  exact-head receipt binding.
* Shared (the same kind of check runs in both places; compare the verification
  before relying on one side): the chat-panel selector
  `test_chat_panel.PanelTests.test_browser_warning_failure_keyboard_refusal_and_live_log`
  runs in hosted `src-api` with `ZF_BROWSER_TESTS=1` (a missing Playwright
  errors, it does not skip) and locally, but only the runner verifies exactly
  one test, no skip and the named test passing; the Trivy gate and SPDX
  generation (hosted image steps, local image group, which also verifies the
  SPDX document); Bicep build and lint and the branding migration regressions
  (hosted `src-namespace`; local `namespace`, `infra` and `migration` groups);
  and the tracked working-data guard (the separate hosted
  `src-no-working-data` job; local `static` group).
* Hosted-only: `actions/upload-artifact` retention of Trivy, SPDX and UX
  evidence, and hosted runner, matrix and path-filter execution.
* Hosted CI is observable only after a push. For an unpublished candidate, state
  hosted CI as not yet observed. A skipped, path-filtered, absent or unobserved
  workflow is never a pass. This guide does not change required checks or
  branch protection; at retrieval on 2026-11-08 the active `mainprotect` ruleset
  listed no required status contexts, so read the PR's actual check results.

Direct local checks for a small employee-chat or browser change, from
`src/api` with the worktree distributions installed (see the
[API guide](./api/README.md)). The runner is the reference for each rule, so
match it rather than a summary:

* Unit modules, lint and types.
* `python -m checks.employee_acceptance_check` with
  `PYTHONPATH=.:src:tests:../core/src:../agents/src:../core/tests:../agents/tests`
  from `src/api` (the runner's and hosted job's path; without it the test
  module is not importable). It runs three named Chromium regressions and is
  accepted only on exit 0 with exactly three tests run and no skip.
* The chat-panel selector, run as `python -m unittest -v
  test_chat_panel.PanelTests.test_browser_warning_failure_keyboard_refusal_and_live_log`
  with `ZF_BROWSER_TESTS=1` and the hosted job's test path
  (`PYTHONPATH=tests:../core/tests:../agents/tests` from `src/api`). Accept it only when the
  output shows `Ran 1 test`, the named test passing, a bare `OK` line and no
  skip.
* `python -m checks.employee_chat_browser_check --axe <pinned axe> --out <new
  external directory>`, with axe-core 4.10.3 whose SHA-256 equals the runner's
  `AXE_SHA256` (verify with `sha256sum`; the harness also refuses any other
  digest). Accept it only when the command exits 0, its output contains
  `PASS employee chat:` and no `skipped`, and `<out>/axe-results.json` is a
  list of exactly three entries whose `state` values, in order, are
  `actual-model-unavailable`, `synthetic-cited-answer` and
  `demo-disclaimer-model-answer`, each with `violations` equal to `[]` and
  `passes` an integer (not a boolean) above zero, and with no `skipped` text
  (matched case-insensitively). The direct `--out` only receives
  `axe-results.json`, so no length limit is evidenced for it; the 58-byte limit
  above is the runner's, which sets browser `TMPDIR` to `<out>/tmp`. The direct
  run keeps its temporary and state directory under `<checkout>/.venv` when
  `ZF_BROWSER_SCRATCH` is unset; when it is set, it must be an absolute path
  outside the checkout or the harness raises an error, so set it that way. Chromium inherits the
  caller's `TMPDIR`, so a short `TMPDIR` is an unmeasured precaution, not a
  requirement.
  The runner copies that file to `employee-chat-results.json` before applying
  the same check. Passing states alone, or a zero-pass or wrong-state result,
  is not acceptance.

A single wrapper for these checks does not exist; adding one, or hosting the
harness in CI, is follow-up work that needs owner direction.

Classification rule for workflow, gate-tool, dependency-manifest and Dockerfile
edits: record the impact classification and its basis in the changes or review
record. A focused classification needs a stated reason that no permission,
pinned action or image, package, secret, deployment path, security control or
gate semantic changed (for example a comment, a typo or an unrelated
documentation link). Any such change and any doubt takes the full tier. A mixed change
takes the strictest applicable tier of its components: two focused components
stay focused, and any full-tier component makes the combined candidate full. Local `--changed` selection (the full matrix for a workflow path, `tooling`
for a gate tool) is a conservative aid, not a tier.

Policy examples. Selections come from `changed_groups` and
`ci-affected.select` for the stated paths; reproduce them read-only (import the
tool by path with bytecode writing disabled) before relying on them.

| Case | Example paths | Tier | Required local evidence | Hosted CI | Never claim |
| --- | --- | --- | --- | --- | --- |
| Documentation or instruction only | `docs/reference/README.md`, `.github/copilot-instructions.md` | Focused | Link review, Git diff, stale-wording search; the hve-builder static, behavior and host gates for a behavior-bearing instruction | Outside the Source CI path filter, so possibly none | Source CI passed; a blanket `--changed` run was needed |
| Documentation under `src/` | `src/README.md` as the only changed path | Focused | Same | Source CI runs; selects no project, namespace or mssql, so the project jobs report success with every step skipped, while the `src-no-working-data` guard runs. Any accompanying `docs/` or `.copilot-tracking/` path widens selection to every project, namespace and mssql | That project tests ran |
| Small employee chat or browser | `src/api/src/zava_forward/api/web/app.js`, `src/api/checks/employee_chat_browser_check.py` | Focused | Direct local checks above; local `--changed` selects `browser` and `project-api` and is an optional aid | `src-api` runs the selector, the employee acceptance check and three other browser checks (design system, regulatory UX and case journey), not the employee-chat harness; `src-namespace` and the `mssql` job are also selected | Hosted CI covers the harness |
| SQL | `src/core/src/zava_forward/core/mssqlstore.py`, `src/core/src/zava_forward/core/sensor_analysis.py` | Full | Complete gate, verified external full receipt; the SQL group includes the retained sensor suite | A `src/core` change selects every project, namespace and the `mssql` job, which does not run the retained sensor suite | A partial receipt; hosted CI covering the sensor suite |
| Bicep or security | `infra/main.bicep` | Full | Complete gate; `--changed` selects only `preflight`, `namespace`, `static` and `infra` and is partial | `src-namespace` Bicep lint and infra tests; what-if only if enabled | A partial receipt, a weakened control |
| Mixed: documentation plus infrastructure | documentation plus `infra/main.bicep` | Strictest applicable (full, because a component is infrastructure) | Complete gate | Union of the above | A lighter tier because most paths are documentation |
| Mixed: documentation plus small chat change | `src/README.md` plus `src/api/src/zava_forward/api/web/app.js` | Strictest applicable (focused, because both components are focused) | Union of the planned local checks, including the direct employee-chat checks | `src-api` runs the selector, not the harness; selection is the same as for the chat change alone | That a full receipt is required, or that hosted CI covers the harness |
| Workflow, gate tool, dependency manifest or Dockerfile | `.github/workflows/src-ci.yml`, `tools/rpi-checks.py` | Classified by actual impact: Full when permissions, pinned actions or images, packages, secrets, deployment, a security control or gate semantics change, or when unresolved; Focused only with a recorded reason that none did | Focused: planned local checks and a diff review of the edit; Full: complete gate. Local `--changed` selects the full matrix for a workflow path and only `preflight`, `namespace`, `static` and `tooling` for `tools/rpi-checks.py`, an aid and not a tier | Source CI when the path filter matches | A focused tier chosen by file name, or a full tier imposed by file name alone |

#### Gate speed controls (issue #470)

Owner-approved 2026-11-02. Every control keeps the gate fail-closed; the
receipt records what ran and what was skipped.

* Parallel groups: `--jobs N` runs independent groups concurrently
  (`project-api` with `project-core`, then images). Omitting `--jobs` (or
  `--jobs 0`) derives N from CPUs, memory and cgroup limits (2 on a 4 vCPU,
  15 GiB box). The single heavy lock, one owned SQL container and serial image
  builds and scans stay in force, so SQL, ports, Docker and the browser are
  never shared between groups.
* Sharded API tests: with N of 2 or more, `project-api` unit tests run as 3
  worker processes, each selecting a deterministic, size-balanced subset of
  the tracked `src/api/tests/test*.py` modules with `-k MODULE.*`. Every module
  is assigned exactly once; a nested test package disables sharding. Before
  the shards run, unittest discovery lists every test id in the snapshot and the
  run fails closed if any id matches no shard pattern. Test cases defined in a
  helper module and imported into a test module (for example `dataset`) run in
  the last shard, and the helper names are recorded. Shard commands are part of
  the trusted matrix and are re-derived from the tree and the recorded helpers
  at verification. Receipt fields: `test_shards`, `shard_helpers`.
* Stdin: every gate command runs with stdin redirected from `/dev/null` (`subprocess.DEVNULL`); the
  wrapper itself still needs `< /dev/null` so a terminal prompt cannot hang it.
* Scoped skips: `--changed` skips project groups and image builds whose
  paths, or whose dependencies' paths, are untouched (a `src/api`-only change
  skips the agents, orchestrator and importer images and projects). The
  receipt has `scope: partial` when groups are skipped and records every skipped group with its
  reason in `selection.skipped` and `skipped`. Unmapped paths still select
  the full matrix, and the receipt scope follows the groups actually selected;
  a `--changed` receipt never satisfies the full tier by policy, whatever its
  recorded scope.
* Image layer cache: scanned image builds reuse unchanged Docker layers by
  default (receipt `image_cache: layer`). Trivy still gates every built image,
  so a stale `apt-get upgrade` layer fails the scan rather than passing. Use
  `--fresh-images` (receipt `image_cache: fresh`) for `--no-cache` builds.
  Policy: a full-scope receipt must use fresh images. Full-scope runs build
  fresh automatically, and `--verify-receipt` rejects a full-scope receipt (or
  any receipt in its resume chain) whose `image_cache` is not `fresh`. Layer
  mode is for partial (`--changed`) receipts only. The logo stress build is
  unchanged.
* Base-match relaxation: a partial (`--changed`) receipt stays valid when
  `origin/main` has moved only by a fast-forward whose changed paths either
  are already in the gated head, or are docs/tracking/support paths or markdown
  outside `src/`,
  or map to groups disjoint from the candidate's selected groups and are not in
  its changed set. Moves touching an unmapped path, the gate matrix, workflows,
  a changed path or a dependent project (for example `src/core`) fail
  verification with the blocking path named. Full-tier receipts and
  `--exact-base` always require the exact current base, and a gate run itself
  always requires the exact base. Verification prints `BASE RELAXED` with the
  evidence when it applies.
* Batch merge: rebase the PRs into one stack on current `origin/main`, then
  gate the tip once, listing each PR head in order:
  `--changed --stack HEAD1 --stack HEAD2 --stack TIP` (`TIP` must be `HEAD`).
  The receipt records `stack`. While merging in order with a fast-forward or
  rebase-and-merge that keeps those commits, verify from the tip checkout with
  `--verify-receipt R --base <current-origin-main-sha> --stack-member <PR head>`;
  `origin/main` advancing along the gated stack is accepted. Independent
  exact-head review and hosted CI remain required per PR, and a squash merge
  or a stack member changed after gating needs a new run. Use `--all` for a
  full-tier stack. The receipt binds only the tip `HEAD`: intermediate stack
  member heads are not individually gated, and each relies on its own hosted CI
  run. `--stack-member` checks that the commit is a recorded stack head and an
  ancestor of the verified `HEAD`; it does not prove that member was tested on
  its own.
* Resume: `--resume FAILED_RECEIPT` takes the extras, selection and `stack`
  from the failed parent, so `--stack` is ignored on resume. The child reruns
  only the groups the parent did not pass. `--fresh-images` (implied for full
  scope) applies to the groups the child reruns, and groups inherited from the
  parent keep the parent's cache mode, which is why full-scope verification
  walks the whole chain. The child plans its own shards from its `--jobs`
  value and records them in its own `test_shards`; verification re-derives
  commands only for groups the child executed, so a parent that ran
  `project-api` sharded and a child that reruns it unsharded (or the reverse)
  are each checked against their own receipt.
* Receipt format: `selection` now carries `skipped`, so partial receipts
  produced before this change fail verification with a selection mismatch and
  must be regenerated. Base relaxation also refuses any moved path read by the
  preflight, namespace or static groups (workflows, infra, tools, root files,
  dependency manifests, compiled `src/*/src` code), markdown under `src/`,
  tooling or extra checks, and every non-inert move when the candidate selected
  no project group (for example a docs-only candidate).
* Unit suite timeout (issue #470): the `project-core` unit suite has a 3600 s
  ceiling (`SUITE_TIMEOUTS` in `tools/rpi-checks.py`); other project suites keep
  1800 s. Core took 1535 s sequentially on a loaded host (4059 tests), which
  left too little margin under 1800 s. The ceiling only bounds a hang; a timeout
  or failing test still fails the group. The planned and executed value is part
  of the command identity, so receipts made before this change with a 1800 s
  core suite fail verification and must be regenerated.

#### Measuring full-gate scheduling

Compare the existing serial baseline (`--all --jobs 1`) with parallel scheduling
(`--all --jobs 3`) at the same clean committed HEAD and reviewed main base.
Use a new external output directory for each run, with no `--changed`, resume
or differing extra selectors. The runner already owns
`/tmp/ama-rpi-heavy.lock` whenever a browser, SQL or image group is selected
(focused runs with only project, static, infra or migration groups skip it);
normally use its `--lock-timeout 600`, not an outer
`flock` around this self-locking command. Other heavy validation must use the
same lock. When the owner explicitly authorises outer queued admission, pass
the inherited util-linux lock descriptor so the runner does not reopen and
deadlock against that same lock:

```bash
flock -w 1800 /tmp/ama-rpi-heavy.lock python3 tools/rpi-checks.py \
  --all --jobs 3 --heavy-lock-fd 3 --base "$BASE_SHA" --out /tmp/rpi-ISSUE-queued
```

`--heavy-lock-fd` checks the regular-file descriptor against the non-symlink
shared path, duplicates it and asserts exclusive nonblocking ownership. It
does not prove historical acquisition or release/close the caller's original
descriptor. The runner closes only its non-inheritable duplicate; its ordinary
subprocesses exclude inherited handles. Continuous exclusion covers execution
and verification, and default standalone admission is unchanged. A wrong,
invalid or independently contended descriptor fails closed. The caller owns
outer-lock release; this interface grants no queueing or publication authority.

```bash
python3 tools/rpi-checks.py --all --jobs 1 --lock-timeout 600 \
  --base "$BASE_SHA" --out /tmp/rpi-ISSUE-serial \
  > /tmp/rpi-ISSUE-serial.log 2>&1
python3 tools/rpi-checks.py --all --jobs 3 --lock-timeout 600 \
  --base "$BASE_SHA" --out /tmp/rpi-ISSUE-parallel \
  > /tmp/rpi-ISSUE-parallel.log 2>&1
```

For each run, record the command exit, receipt path, HEAD/base, selected
groups/extras, requested jobs and admitted `receipt.jobs`. Measure the same
execution interval in both logs: from the runner's `Lock ... acquired`
timestamp to `receipt.sealed`. Report queued-to-acquired time separately.
This interval includes setup, checks and cleanup but excludes lock queueing
and final receipt verification; summed command durations are not parallel
wall time. Independently verify each receipt with the default full scope.

Only two passing, verified full runs with serial admission of one worker and
parallel admission above one support a full serial/parallel comparison.
Compare tool/package versions, CPU/memory admission conditions and selected
inputs; disclose scanner-database, download/cache and serial-first order
effects. Fresh output directories do not make Docker or host caches cold.
Material uncontrolled differences make the observations noncomparable, not
proof of a scheduling speedup. A single ordered pair is descriptive, not a
statistical performance guarantee. Failed or incomplete runs, partial receipts,
lock timeouts or parallel admission capped at one leave the parallel timing
criterion unproven; preserve their evidence without substituting historical
partial timings. Record successful full timings and these qualifications in
the delivery PR. Later evidence commits invalidate these receipts for final
publication, but do not erase their historical benchmark observations.

Benchmark attempts on 2026-11-02 (owner-authorised; 4 vCPU AMD EPYC 9V74,
15 GiB, Python 3.12.3, `--all --jobs 1`, outer lock held by a
`--heavy-lock-fd` wrapper) produced no passing full run, so the serial/parallel
comparison is still unproven. These are single attempts, not a baseline:

| Attempt | Result | Command time (sum of commands) |
| --- | --- | --- |
| 1 (base `fb6cdcd6`) | Failed after 3935 s wall: `infra` hit its 1800 s timeout | core 443 s, agents 45 s, api 761 s, orchestrator 37 s, importer 24 s, namespace 36 s, static 17 s, browser 131 s, mssql 435 s, infra 1984 s (about 1800 s was the hang); migration, images and logo never ran |
| 2 (base `c9a4f092`) | Ended mid-run during `browser` after about 32 min; no receipt | not recorded |
| 3 (base `1294b07e`) | Interrupted by SIGTERM after 10 min; failed receipt | core 416 s, other project groups 106 s, namespace 40 s |

The `--jobs 2` arm was never run. Worker admission here is
`min(jobs, 4 // 2, (12 GiB - 1 GiB) // 4 GiB)`, so `--jobs 3` also admits two
workers. Attempt 1 hung because the `count=2` case of `test_setup_entra` prompts
through `input()` when stdin is a terminal and the wrapper ran under tmux; run
the gate with `< /dev/null`. The host was not idle: other agents' gates queued
behind the lock and at least one unit-test run (22:56 UTC, during attempt 2) ran
outside it (load average 1.5 to 2.7 at sampling). Attempts 2 and 3 were ended by
an external signal of unknown origin. Fresh output directories reuse the host
pip/Docker/Trivy caches.

Use a new external output directory for every run; never overwrite a failed
receipt. The runner tests a fresh detached exact-HEAD checkout, installs each
project's existing dev dependencies with pip into isolated external venvs and
installs all five namespace distributions side by side. It runs their existing
unit/dependency/Ruff/mypy suites, infrastructure/Bicep/actionlint, JS/compile/
tracked-data guards, migration, actual Chromium/design-system/regulatory/axe,
real SQL Server selectors, four Docker contracts and a separate logo-mode
stress build, fixable HIGH/CRITICAL Trivy gates, full reports and SPDX.
No app data or credential environment is inherited. SQL tests drop tables:
the runner accepts only its own labelled local container and random loopback
port, never a configured database. It serializes gates with the shared `/tmp/ama-rpi-heavy.lock`, bounds independent
workers by CPU affinity/quota and host/cgroup memory (two CPUs/four GiB per
worker plus one GiB headroom), and serializes SQL/image work and shared-venv
mutations. Editable setup precedes snapshot readers. It cleans only its owned
containers and checkout; retain verification images until receipt verification
has succeeded.

Install missing prerequisites from trusted pinned sources after an actual
missing-tool/dependency result; preserve project pins. No uv, remote model or
cloud fallback is part of this command. Browser/system-library or scanner/DB
failures block the gate. General-discovery opt-in skips and the one inherited
JSON-only SQL non-applicability are enumerated by test ID and reason; unexpected
required integration skips fail. Existing private-data, real AI, Azure/OIDC,
reviewer protection, privileged what-if and deployment acceptance remain
separate controls, not local successes.

The required local `browser` group also runs
`python -m checks.employee_acceptance_check` immediately after installing
Chromium, without requiring `--extra-test`. It uses the pinned source-CI
`PYTHONPATH=.:src:tests:../core/src:../agents/src:../core/tests:../agents/tests`
from `src/api`. The CLI runs the three maintained employee acceptance Chromium
regressions; both runtime and receipt verification require three reported tests
and zero skips. Its exact command, cwd, import paths, suite/integration flags
and successful exit are mandatory evidence. Qualified discovery skips cannot
replace that execution, and the SQL-only non-applicability exception does not
apply to this CLI. Synthetic Chromium results do not establish live employee
identity or case acceptance.

The same group runs
`test_chat_panel.PanelTests.test_browser_warning_failure_keyboard_refusal_and_live_log`
with `ZF_BROWSER_TESTS=1` and the API/core/agents test paths. Its verbose unittest
log and executed/skipped counts are required receipt evidence. Only that exact
test ID with reason `opt-in local Chromium` is accepted during non-integration
`project-api` discovery; its skip remains recorded, not counted as execution.
The dedicated browser command must actually execute: missing/changed command
identity, zero execution, dependency failures and unexpected skips block the
gate and receipt verification. Execution and verification also require exactly
one verbose successful result for that test ID, one reported test and zero skips.
An unrelated, missing, duplicated or additional result cannot substitute for the
named case, even when aggregate counts and log hashes match.
This local coverage adds to, not changes, the
hosted workflow coverage inventory.

General discovery also recognises the exact reason
`Chromium is installed by the later browser-check step` from the browser asset
URL regression when the executable is not yet installed. Both Chromium reasons
are enumerated explicitly; the chat-panel reason retains its narrower test-ID
and `project-api` boundary above. Recognised skips remain visible in receipt
counts, never count as execution and still fail in required integration commands.
Unknown or changed reasons fail closed. Recognising the asset discovery skip
does not prove that its browser regression subsequently executes.

Gate-parser unit fixtures capture their synthetic command transcripts locally.
The outer tooling suite must report only its actually executed tests, not
fixture skip lines; the regression checks that transcript with the unchanged
skip parser. Browser callbacks bind iteration-specific route state, and the
required isolated browser lint/format checks remain enabled.

ShellCheck is a required preflight dependency, not an optional actionlint
enhancement: native workflow lint must analyze shell scripts as hosted lint
does. Its version is logged and its binary identity is receipt-bound; a missing
or changed ShellCheck blocks the complete gate or receipt verification.

For issue-specific additional unit contracts, repeat a reviewed selector such
as `--extra-test api:test_module.Class.test_method`; the module must be tracked.
This is an argv-based unittest interface, not a shell-command dispatcher.
Receipts are inert evidence: their command arrays are never replayed.
Verification hashes bounded environment configuration, interpreter files/link
identities, distribution metadata and startup files as data. It never launches
receipt-adjacent Python/pip or imports `.pth`/customization code. Missing,
symlinked package/startup metadata, exceeded bounds or changed identities block
verification; a matching receipt sidecar does not establish executable trust.

Keep the authoritative receipt outside git to avoid self-reference. It binds
HEAD/tree/base, matrix/helper/tool/package identities, command logs, images and
fresh scan DB metadata. A committed evidence copy is historical. Every later
commit, correction or rebase requires a new selected-tier run, as does a
relevant tool/image identity change. A changed base requires a new run for a
full receipt or `--exact-base`; an existing partial receipt may stay valid only
when verification prints `BASE RELAXED` under the base-match rule above, and
otherwise needs a new run. Dirty, untracked and ignored candidate inputs are
refused. Fetch main again and verify immediately before independent exact-head
review and push; if it moved, reconcile under the issue's approved RPI scope
and rerun. Preserve original adverse findings. Local verification is not a
replacement for independent review, owner publication permission or retained
hosted checks, and it does not authorize changing required contexts.

### Targeted preflight and gate timing (issue #1830)

Before committing and starting a full gate, run exact unit selectors with
`python3 tools/rpi-checks.py --preflight PROJECT:test_module[.Class.method]`
(repeatable). It reuses the reviewed selector grammar, requires a tracked test
module, and fails closed on a failing run, zero tests or skipped tests. It
needs no `--base` or `--out`, takes no lock, writes no receipt and mutates no
source. It rejects gate-only options (`--base`, `--out`, `--extra-test`, `--jobs` and
the like) rather than ignoring them. Its output is development feedback only and never satisfies a full-tier
receipt or a hosted check.

```bash
python3 tools/rpi-checks.py --preflight api:test_production_config_a11y_check
```

For browser or SQL paths, rerun the one affected script directly with its real
prerequisites (for example `python3 src/api/checks/<name>_browser_check.py`
with Playwright and a local server, or the SQL test class named in the group
contract); a missing prerequisite blocks the check, it is not skipped or faked.

To benchmark the gate, retain each receipt directory, then compare the
per-command start and end timestamps across receipts with the same host, head
and base. The wall time is the span from first start to last end; group
durations overlap under `--jobs` and must not be summed. Record the queue wait
from the `Lock queued ... acquired` line. Optimization candidates are measured
from the longest command and repeated setup, and no mandatory group, browser,
SQL, scanner or fresh-image control is removed by this method.

### Stabilization validation ladder

For the coordinator's recurring checkpoints (#440), select checks by the
affected requirements, contracts and journeys; this is not an unconditional
full suite after every edit. Use the owning project READMEs and existing
Source CI selectors rather than inventing another command matrix:

1. Run the smallest failing reproduction and focused regression/unit/static
   checks first. After each correction, repeat that reproduction before
   widening validation; preserve the original failure evidence.
2. Run affected-package suites, dependency boundaries, lint and type checks
   using the installed `src/` distributions and documented shared test
   fixtures, never a `PYTHONPATH=mvp` workaround.
3. Exercise relevant local cross-package HTTP/browser journeys, actual
   disposable SQL Server persistence and Docker/non-root contracts. Use
   constructed synthetic data, not default/private `ZF_DATA`, a configured
   real database or paid model calls. Preserve auth/role isolation, resident
   consent and human-approval controls, explicit model failure/unavailable
   states and usable manual paths. Mocks, SQLite and worker skeletons do not
   establish SQL Server, real AI, deployed workloads or live approval.
4. List any Azure-only residuals explicitly. Admit them only when all relevant
   local checks pass, action-specific authority is valid, complete all-in
   cost headroom is evidenced (including accrued charges, outside-group
   liabilities, remaining resources, tranches and reserve), and the approved
   plan has finite commands/scope, budget, time window, stop conditions and
   exact owned-resource cleanup boundaries. All conditions are required.
   Unknown or partial evidence blocks Azure-dependent work only; independent
   local work continues. A budget ceiling is not spending permission or
   incremental headroom. Use the current
   [owner budget decision](../docs/case_study_48_addendum.md#revised-owner-budget-decision-2026-10-22),
   not historical forecasts: USD 700 is replacement all-in, authority expires
   2026-10-25T16:02Z, and complete headroom remains Unknown until its refresh
   gate is met. This guidance grants no Azure or real-model authority.

Before heavy validation, check the actual shared-lock holder/process, not
just whether the lock file exists. Use the existing runner with
`--lock-timeout 0` for nonqueued admission; do not launch duplicate or waiting
gates, interrupt a foreign owner, inspect/reuse its output, or poll for its
release. If busy, record the affected validation as blocked with its exact
source, remaining checks and resume condition, then continue independent
lightweight work. Resume only on a later explicit coordination event after
ownership is free. Each admitted run owns its evidence and cleanup; remove
only its exact owned resources, not foreign sessions, containers or data.

Record actual commands/exits/skips and source/environment identities in the
checkpoint evidence; distinguish local/Azure observations from
implemented-unverified, deferred, blocked and unknown outcomes. Missing
relevant prerequisites or failed local checks stay unmet, not cloud fallbacks.
Once corrections and the original RPI Review are stable, require the selected
tier's evidence under the [local RPI gate](#local-rpi-gate) policy for the
committed final candidate before publication. Full-tier candidates require the
complete gate and its current-main, exact-head receipt; focused-tier candidates
require relevant unit and focused checks, not a full receipt. Neither tier
replaces human/hosted approval gates. The
[demo-only quick-fix exception](#demo-only-quick-fix-exception) can waive the
full local gate and receipt for the explicitly approved demo deployment only.

## Images

The [cut-over evidence pack](../docs/architecture/cutover-evidence-pack.md)
records the source-image build attempts, image digests, remote runtime checks
and failed Azure bootstrap for #200/#201. With no local Docker, the tested
remote alternative is
`az acr run -r <registry> -f acr-cutover.yaml --timeout 1800 src` from the
repository root. [acr-cutover.yaml](./acr-cutover.yaml) enables BuildKit for
the existing `RUN --mount` instructions, tests UID/read-only/capabilities/data
paths (and agents dependency isolation), then pushes run-ID-specific tags.
This is not a deployment or vulnerability scan. The context retains only the
API's explicit runtime golden-file exception; other evals/tests/data stay out.
This historical remote route is not a fallback for a failed local RPI gate.

The build context is this `src/` folder, because a workload image also needs `core`:

```bash
docker build -f src/agents/Dockerfile -t zava-forward-agents:local src
```

Each image pins the `python:3.12-slim-bookworm` base by digest, runs an in-image
`apt-get upgrade`, uses UID/GID 10001:10001, copies named packages only and
contains no working data. The latest same-tag digest was checked on 2026-10-16
and is unchanged. Dockerfile alone cannot configure kernel mount flags or
capability bounding sets: supply them at launch. Images retain their direct
Python CMD with no fail-closed ENTRYPOINT guard, so Container Apps can start
them despite lacking these kernel controls. Non-root does not imply a
read-only root, dropped capabilities or NoNewPrivs.

```bash
docker run --rm --read-only --cap-drop ALL --security-opt no-new-privileges \
  --tmpfs /tmp:rw,nosuid,nodev --tmpfs /state:rw,nosuid,nodev,uid=10001,gid=10001 \
  zava-forward-agents:local
# From repository root, after building each image:
python src/check-container.py agents zava-forward-agents:local
```

Working data is mounted read-only at `/data` and writable state at `/state`;
the location follows `ZF_DATA` and is never under `src/`. `src/.dockerignore`,
the API's allow-list `Dockerfile.dockerignore`, and the
`/src/**/data/` gitignore entry keep data out of images and git.
The [hosting limitation](../infra/README.md#hardened-source-image-rollout-118)
means hosted hardening acceptance remains Partial. Runtime flags are enforced
by local/CI Docker contracts, not claimed as available on Container Apps.

## CI

The [deployment pipeline](../infra/README.md#github-deployment-pipeline-refs-138)
adds a separate manual, protected-environment release from `main`: four fresh
images, hardened startup, the same fixable/full Trivy policy, run-versioned
registry tags and immutable deployment digests. Build/test jobs have no cloud
credentials; publication and deployment use separate OIDC identities on private
ephemeral runners. Source CI now filters image builds by project paths and
transitive dependencies without renaming any existing checks. Application unit,
lint and type checks run for the projects `tools/ci-affected.py` selects, which
fails open to every project on doubt. No Azure workflow was run for
this implementation; federation, approvals, quarantine release and live checks
remain setup/acceptance gaps.

The `src-api` browser step also runs the
[regulatory alert/chat UX regression](./api/README.md#local-engineering-checks)
with hash-verified axe 4.10.3. A failed pinned download or integrity check
blocks the browser gate; it is not silently reduced to non-axe assertions.
The job uploads JSON evidence with explicit axe execution status.
API unit discovery also works with runtime-only installations: importing the
regulatory harness does not load Playwright. Pure target-size and axe-integrity
tests remain enabled without a browser; an isolated regression blocks accidental
eager Playwright imports even in dev environments. Playwright stays in the API
dev extra for typed browser checks, which still run in the dedicated CI step.

[`.github/workflows/src-ci.yml`](../.github/workflows/src-ci.yml) retains the checks
`src-core`, `src-api`, `src-agents`, `src-orchestrator`, `src-importer`,
`src-namespace` and `src-no-working-data`, and now independently owns the
legacy `mssql` job with its exact selectors. It also retains the legacy
compile/migration/JavaScript/data guards, separate unreadable-logo build and
SPDX coverage. The new local runner/tests and migration tool/requirements
trigger Source CI. Its normal cadence is one consolidated workflow per
eligible PR update, not one run per PR lifetime; ordinary main-push repetition
is removed. Both legacy workflow files remain dispatch-only for rollback.
Their duplicate `test`, `image` and `validate` contexts are not fabricated;
the owner/coordinator must verify required-context mapping before merge,
especially where protection APIs are unavailable. No remote workflow state or
repository protection is changed by these files. Restore the previous triggers
and explicitly re-enable a disabled workflow only under owner direction if
transition coverage or enforcement regresses. Manual release and the privileged
Source CI workflow_run what-if boundary are unchanged.

API packages only core, agents and API; Bicep selects the separate orchestrator
image. The API entry point is `python -m zava_forward.api`; CI version probes
import its version instead of starting the server. Runtime/generated data
default to the per-user `ZF_DATA` folder, never under `src/`. Existing temporary
Ruff/mypy migration exemptions remain; general cleanup is separate work.

Workflow/check naming remains unchanged for branch-protection continuity, following
the issue #200 owner decision of 2026-10-15. The post-cut-over naming question must
be resolved in one deliberate PR. The owner-authorized directory retirement is
recorded in the [2026-10-27 cut-over note](../docs/architecture/cutover-evidence-pack.md#owner-authorized-directory-retirement-2026-10-27);
it does not assert new Azure deployment, private backup, full-suite parity or
rubric acceptance evidence.

### Hardened image CI (#118)

Each of the four image matrix entries runs [check-container.py](./check-container.py)
with `docker run --read-only --cap-drop ALL --security-opt no-new-privileges`.
It verifies root mount flags, an actual EROFS
write failure, writable `/state`, UID/GID, all capability sets, NoNewPrivs, and no
baked working data. Five negative probes per image independently omit
read-only-root, capability dropping or NoNewPrivs, or change UID/GID; the
external contract must reject them, not the shipped image entrypoint.
Both hardened and plain non-root launches run each image's default command.
The API starts its real HTTP server on an empty constructed fixture and checks
health and PNG delivery in both modes. The other default CLIs still print a
version; this does not prove a queue worker or actual Azure startup.

Trivy gates only HIGH/CRITICAL OS and library findings that have a fix, using
the scanner option `ignore-unfixed: true`, not a vulnerability ignore list.
[trivy.yaml](./trivy.yaml) explicitly uses `/dev/null` as the ignore file: no
ignore lists, baselines or repository-discovered config suppressions.
Each workflow also runs a non-gating scan (`exit-code: "0"`,
`ignore-unfixed: false`) and uploads `trivy-*-all.json`, retaining all
HIGH/CRITICAL findings including unfixed packages alongside the fixable gate
JSON. Scanner execution errors still fail visibly. Reports and SPDX upload
even when the gate fails. A runtime failure after a successful build does not
skip its scan. Source CI generates SPDX for all four source images; disabled
legacy workflows are not coverage for a PR. No workflow deploys as part of this change.
The initial 2026-10-16 full scans found 61 HIGH and two CRITICAL package findings
per image (16 unique CVEs, all unfixed in Debian 12.15). A green fixable-only
gate is not a vulnerability-free image or hosted-hardening acceptance. See the
[acceptance audit](../docs/architecture/cutover-evidence-pack.md#deployment-hardening-audit-118-2026-10-16).
