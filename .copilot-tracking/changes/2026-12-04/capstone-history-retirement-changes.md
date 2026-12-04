---
title: Capstone History Retirement Changes
description: Implementation evidence and validation for the owner-approved history retirement
ms.date: 2026-12-04
---

## Status

Implementation and focused validation complete; ready for the requested
standard RPI review. No commit, push or PR is authorized.
The task begins at HEAD 16de7fdec61318524c3a963bdf28a918b456ea98 on
cleanup, with existing staged disclosure cleanup and owner paper deletions.

## P01-T01: Preservation

The retirement receipt at
docs/reference/resources/capstone-history-retirement-2026-12-04.json records
all 63 selected paths, sizes, SHA-256 values and restore sources. Fifty-three
versions match the existing private snapshot, nine newer text versions match
the published cleanup commit, and one sanitized baseline was reconstructed
exactly from its private original. A temporary archive was fully read back;
each selected member was restored and compared before removal. The temporary
archive was removed. The three obsolete tool inputs also have verified Git
restore identities. No new permanent backup or remote write was made.

## P01-T02: Dependency Reconciliation

The history directory and exactly 63 tracked members are absent. The
17 original recovered-cost table rows remain in
docs/reference/resources/ai-tokenomics.md under Recovered Council Comparison
(2026-10-24). The original seven process-table rows and their human, resident,
safety and hypothesis boundaries remain in
docs/reference/research/company/agent-request-challenge.md under Agents in the
Retrofit Process (2026-10-13). Updated maintained inbound links and the
addendum/PRD's citation targets; no requirement or old Review disposition changed.

Retired tools/cowork-native-recovery/Invoke-Recovery.ps1, its exclusive
content/recovery.json and tools/capstone/Move-CapstoneMaterials.ps1.
The current builder and Invoke-StoryReview.ps1 bytes are unchanged.
The four remaining selected PPTX packages still have no collaboration history.
The regression no longer requires a deliberately removed historical package.

The rebuilt current deck differs from the pre-task delivery in exactly
ppt/notesSlides/notesSlide5.xml, with the old cost-evidence path replaced by the
maintained Tokenomics citation and date. The other 351 members are byte-identical,
including every visible slide, media part, relationship and navigation action.
Generated speaker-script.md and questions-and-answers.md differ only in their
candidate hash headers. Refreshed current receipts; kept prior render identity
and PDF unchanged. The full paper subtree, including the tagged supplement
and existing owner deletions, remains untouched.

The owner added two repository-root badge links during implementation. Updated
the local presentation-test resolver to recognize those valid links, matching
the existing repository checker, rather than rewriting the owner's README.

## P01-T03: Validation

Focused tier: documentation, presentation evidence-path maintenance
and removal of unused local authoring tools. No application, infrastructure,
dependency-manifest, permission, security control or gate semantics change.

| Check | Result |
| --- | --- |
| `python3 -m unittest tools.test_capstone_pitch_docs tools.capstone.test_sanitize_metadata tools.test_check_legacy_references -q` | Passed, 50 tests: 35 presentation, 2 sanitizer and 13 link-checker tests |
| `python3 -m pytest .github/rubric/scripts/test_prepare.py -q` | Passed, 83 tests |
| `Invoke-Capstone.ps1 -Action Build` and `-Action Verify` | Passed with history absent: 65 slides, 65 notes, 352 members, 292 baseline members |
| `Test-DeckInsertion.ps1` | Passed source, rejected mutations, physical order and all 108 original navigation actions |
| `Test-CostStatus.ps1` | Passed fixed cost approvals and rejected protected-cost mutations |
| `Test-NativeShapes.ps1` | Passed 32 checks |
| `Test-SourceHashes.ps1` | Passed newline semantics, four source bindings and exact delivery hash |
| Targeted integrity and link/anchor check | Passed: 63 files absent, all 17 cost and 7 process rows retained, 64 preserved-destination links/anchors valid, zero maintained links into history; 14,329 protected file hashes unchanged |
| `python3 tools/check-repo-secrets.py` | Passed, zero findings |
| Ruff on both new metadata helpers; presentation-module baseline comparison | Helpers pass; four pre-existing presentation-test findings unchanged, no new findings |
| JSON parse and staged/unstaged `git diff --check` | Passed |
| `python3 tools/check-legacy-references.py --base HEAD` | Failed on three pre-existing README-private.txt links in untouched staged inputs; zero legacy-reference violations and no new history-related failure |
| Native render, hosted CI and independent exact-head publication review | Not run for this uncommitted local candidate |

Validation used session-only python-pptx/pytest and digest-verified Linux
PowerShell 7.7.0. No dependency manifest or Windows execution policy changed.
The prose scoring tool was unavailable; no score is claimed.

## Reconciliation and Remaining Work

R1-R6 are implemented and covered by the focused evidence above. All plan
markers are complete. No critique ran; there are no unresolved critique
dispositions. The task is ready for one standard, user-owned RPI review against
the plan and this record. No implementation remains in scope.
Original findings and historical receipt claims remain preserved rather than
regraded or represented as fresh validation.

## Follow-Up Items

Owner review before any commit; publication, hosted CI and independent exact-head
assessment remain separate. No history rewriting is in scope.

Existing private-input README rename debt remains in docs/reference/log.md,
docs/reference/research/retrofit-synthetic-data/data-dictionary.md and
src/api/README.md. All three failing targets already appear in the initial
staged versions. This is separate from history retirement; the owner can
authorize its correction in the earlier cleanup. The log remains append-only.
