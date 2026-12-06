# Critique: issue 2736 live (executed once)

Verdict: proceed.
* Risk: a broad pattern could shadow later intents (blocked, missing, next). Mitigated by bounding to a single sentence, 60 characters, and requiring both "questions" and "safety"; add a test that a funding question stays funding.
* Risk: reported live phrase may be model-flake; the rule path is deterministic and no weaker for gates (same facts as existing safety answer).
* Live deployment of the fix is not authorised in this brief; record as unproven live.
Dispositions: both applied directly.
