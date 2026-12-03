---
title: Critique of the 2786 plan
ms.date: 2026-12-03
---

Executed once on the final candidate plan. Verdict: Proceed with changes.

| Finding | Disposition |
| --- | --- |
| The 2782 report already occupies `baseline-fix-2026-12-03.md`; overwriting it loses evidence | Applied: append a new section, keep the 2782 content |
| `make` is absent; claiming `make demo-check` ran would be false | Applied: record the underlying commands |
| #2771 is unmerged; the Send beat must not read as demonstrated | Applied: mark the beat conditional with its status |
| Hand-editing the speaker script breaks the builder contract | Applied: rebuild with pwsh and copy output unedited, then refresh validation.json hashes |
| "Opening line exactly" means dropping the extra sentences in the Say cell | Applied |
| Prune approval vs script that deletes nothing | Applied: record approval and the script gap; no code change |
