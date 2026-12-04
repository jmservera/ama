---
title: Tracking Retention Policy
description: Explicit preservation, durable source ownership and reversible generated-output cleanup
ms.date: 2026-12-04
ms.topic: reference
---

## Ownership and Boundaries

Use `.copilot-tracking/` as ignored local scratch for active research, plans,
details, changes and critique/Review work. Before publication, preserve required
original records under `docs/reference/research/reports/{YYYY-MM-DD}/{task}/rpi/`,
retaining category/date subdirectories, source-to-copy SHA-256 values, original
outcomes and linked evidence needed to substantiate the claim. Summaries in the
log or memory are navigation, not substitutes for original evidence.
Keep sensitive originals in approved private custody rather than copying them
into public reports; publish a labelled safe derivative and custody reference.
Unknown-active RPI records and adverse findings stay intact until explicitly
selected and preserved. Completion, age, duplication or an unreferenced path
alone does not authorize deletion. Preserve original RPI evidence and the
[selected-tier local publication gate](../../../src/README.md#local-rpi-gate),
independent review, hosted checks and human approval requirements.

Promote reusable builders to `tools/` and durable evidence to the appropriate
`docs/` area. Keep editable sources and pinned input baselines distinct from
regenerable outputs. Final deck delivery locations remain unchanged. For new
runs, put heavy generated previews, candidate packages, exports and transient
validation output in explicit external scratch or an approved artifact store
by default; retain dated tracking records of commands, inputs and outcomes.
This does not authorize moving or deleting existing records automatically.

## 2026-12-04 Whole-Folder Retirement

The owner selected the entire existing tracking folder for retirement after
consolidation into the knowledge-base log and memory, confirmed a backup in
another private repository, and chose ignored scratch with publication-critical
original records preserved under `docs/reference/research/reports/` for future
work. This finite instruction supersedes the earlier statements below that
unselected tracking files remain in the checkout; it does not authorize
automatic deletion of future work.

The [local evidence folder](../research/reports/2026-12-04/tracking-retirement/evidence/)
retains the files needed by existing citations and their available dependencies.
Its [manifest](../research/reports/2026-12-04/tracking-retirement/evidence-manifest.json)
maps former paths to retained files and records source/stored hashes and any
navigation or privacy changes. Required original capstone-history RPI records
also remain byte-preserved under reports. Other originals remain in the
owner-confirmed private backup, not behind Git-commit navigation links.
All 24,028 tracked file versions were independently compared before removal.
A temporary full snapshot, including five ignored review files, was read back
and all 24,033 files restored and hash-checked before removal. The private
backup's contents were owner-confirmed, not independently inspected.
The five ignored review files also have separate owner-only local custody;
that local copy is not durable across VM loss.
The [retirement validation record](../research/reports/2026-12-04/tracking-retirement/validation.json)
records the selection identity, validation and limits.

Maintained document links point to retained local evidence files. Earlier
append-only log entries remain unchanged; use the evidence manifest to locate
their former tracking paths. Other embedded
paths and dated observations, including presentation source citations and
activity counts, remain historical rather than promises of a live directory.
The current capstone builder, baseline, delivery and media remain outside
tracking. No Git history rewrite, acceptance regrading, new authority, change to
validation thresholds or remote write is part of this retirement.

### Recovering Retired Tracking Records

Read retained files through the local evidence manifest. If an unretained
original or editable working set is needed, request the owner's private backup.
Restore into a new empty directory outside the checkout, never over existing
work. Do not substitute historical Git-commit links for required local evidence.

For a historical mentor-deck update, recover its authored content YAML,
research and build/review records before editing; a generated PPTX is not the
editable source. Inspect the isolated restore and verify the snapshot identity
before a separately requested copy back to ignored scratch. Private-only files
are not part of the public evidence collection.

## Explicit Cleanup Contract

Each cleanup needs an approved finite per-run path manifest, not an age rule,
glob or automatic historical sweep. Archive the entire existing tracking
snapshot outside the checkout, including untracked files and opaque symlink
identities without following their targets. Record member types, sizes and
SHA-256 values; refuse unsafe paths, changing or unreadable inputs.

Verify full archive readback and restore every selected member into new empty
external scratch before pruning. Compare restored hashes and check all selected
and protected source bytes before removal. Refuse drift or changed selection;
do not weaken the guard. Journal pending/actual removals and verify protected
bytes again afterward. Stop and inspect any interruption before using explicit
recovery. An archive is preservation evidence, not permission to prune more.

## PR 438 Local Archive

The [compact manifest](../resources/tracking-retention-manifest.json) binds
exactly 115 historical generated files / 26,219,104 logical bytes to archive
member names and SHA-256 values. The
[promotion receipt](../resources/tracking-retention-promotion.json) records
copy identities, validation and actual prune accounting. The local archive is:

```text
~/.local/share/ama/tracking-archives/2026-10-24-pr438-hex6oe57/tracking.tar.gz
SHA-256: 06e9c007eaad0d3c9d30eb885176ceae87902cda51ec14130550c7be5a9a5f05
```

Its full inventory is `receipt.json` beside the archive; actual deletion events
are in `prune-journal.jsonl`. All 115 members were restored to `restore-selected/`
and checked against `restore-selected/restore-proof.json` before removal.
The owner-only local archive is not a public artifact or a guarantee of
availability on another machine or in perpetuity. Transfer and verify the
archive and receipt through an approved store before relying on them elsewhere.
The repository manifest alone cannot restore bytes.

Historical handover/review links to the selected previews and two duplicate
decks are now archive-backed, not live-local links. Use the exact manifest
member path to locate the preserved version, including adverse render images;
rendering the corrected deck does not recreate those original findings.
All unselected tracking entries, the current 89-file native build, its original
PDF, current previews and mentor YAML remain in place. Both current duplicate
delivery outputs remain. This reduces checkout files, not Git history or total
storage including the external archive.

From the repository root, verify and restore the exact selection to a new,
nonexistent external directory:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python tools/tracking_retention.py verify --repo .
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python tools/tracking_retention.py restore --repo . --output "$HOME/.local/share/ama/tracking-archives/pr438-restore-new"
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python tools/tracking_retention.py check-protected --repo .
```

Restore refuses an existing destination, traversal, link escape and overwrite.
Inspect the isolated restored files before any separately authorized copy back
into a checkout. Old tooling expecting a pruned working-output path requires
that explicit restoration; do not rewrite historical validation as a new run.
The full-snapshot protected check is specific to the unchanged PR 438 snapshot:
later legitimate tracking edits require their own preservation contract, not
a bypass or a false claim that this historical check still passes.

## Durable Reproduction and Evidence

Use the [current capstone source guide](../../capstone/source/README.md)
for the current 65-slide native/JSON build, retained media and external-output
commands. The owner retired the obsolete capstone history folder on
4 December 2026, together with its six-slide recovery entry point and the
one-off reorganization mover. The shared native-shape helper remains.

The [history retirement receipt](../resources/capstone-history-retirement-2026-12-04.json)
records the finite 63-file selection, hashes and verified restore readback.
Custody uses the owner's existing private snapshot and the published cleanup
revision for nine newer text versions; the sanitized historical baseline was
reconstructed exactly from its preserved original with the retained sanitizer.
A temporary selection archive was fully read back and restored, then removed.
No new permanent local archive or remote write was needed.

The same receipt preserves the earlier 15-export selection and archive hash.
That older owner-local archive was not reverified in this run and is not
guaranteed available on another machine. Original handoffs, findings and
embedded paths remain recoverable from the recorded Git revisions; immutable
tracking and append-only log entries remain unchanged. Live cost workings and
process-map text were integrated into maintained syntheses. This finite owner
decision grants no wider historical deletion authority and changes no review
or publication gate.

Exactly 12 byte-preserved assurance/PRD files are grouped under
[reports](../research/reports/). Their siblings, original FAIL/Blocked outcomes,
anchors, source dates and embedded original paths are unchanged. Originals
remain in tracking. Promotion is not independent regrading, remediation closure,
current-price research, Finance approval or operational acceptance.
