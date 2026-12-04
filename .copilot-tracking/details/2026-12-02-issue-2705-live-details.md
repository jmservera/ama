# Details: issue 2705

Phase 1: `DOCUMENT_KIND_TOPICS` EPC, Survey, Design, Consent, Funding evidence to a capability and question. Returns kind, status, notice, sources (id, title, provision, authority_type, status, review_status, completeness, official_url, citation), gaps.
Phase 2: `App.references = references`; handler helper `kind_references(kind)`; read-doc response adds `references`; gap-check items add `references`.
Phase 3: `app.js` `documentsPanel`: row-anchored result, focus and scroll, footer wording, `referenceLinks`.
