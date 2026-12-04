# Plan: issue 2705 documents tab UX

* [ ] 1. Core: `document_references(grounding, kind)` in `reference_grounding.py` (kind map, no excerpt text) plus unit test.
* [ ] 2. API: `App.references`; attach `references` to read-doc (by document kind) and gap-check items; test.
* [ ] 3. Web: relocate result under row, focus, aria-live; reword footer; render reference links; test and browser proof.
* [ ] 4. Validate: targeted tests, accessibility baseline, content standard, scenario manifest SHA if a check changes, ruff, mypy.
* [ ] 5. Research note with evidence; changes record with per-criterion table.
