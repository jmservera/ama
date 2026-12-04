---
title: Issue 2773 r2 research
ms.date: 2026-12-03
---

Research disposition: executed (second pass, parent task issue-2773-live). Planning Readiness: Ready.

Findings

* Live revision is now `0000327` (image `b7403a68d`, main head after #2774). The first pass saw `0000323`, where every grounded question was isolation-withheld on a 6-character value. Re-run of all 30 cases on `0000327`: no 6-character withholds; 9 answers, 13 abstains, 6 withheld, 2 refused.
* Hosted judge (evaluator v9 re-registered, `gpt-6.2-sol`): 16 of 29 passed (55%); SG-002 was excluded because the prepare step's personal-data pattern check rejected its reply text (UK postcode pattern). Abstain 12/13, refused 2/2, withheld 0/6, answer 2/8.
* Remaining live withholds (Log Analytics, content-free diagnostic): `isolation-withheld gate=citation|reply scope=other-case match_len=8 field=contacts.n.purpose/documents.n.analysis.gap.source` (4 lines) and `match_len=10 field=finance.invoices.n.status` (2 lines).
* Code: `documents.n.analysis.gap.source` holds the closed provenance labels `template` and `decision` (`gap_check.py` lines 180 and 328; `doc_analysis.py` copies it). They are 8 characters and ordinary words in reference text, so they are counted as other-case withheld values. The 10-character invoice-status value and the contacts purpose value could not be identified without reading other cases' stored data (not done).
* Defect candidate: closed provenance labels in `analysis.*source` fields are not case content. Same class as #2774 (one-word upload reasons).
