# Critique: issue 2736 plan (2026-12-05)

Executed once on the final candidate plan. Verdict: proceed with amendments applied directly.

* Risk: replacing the notice for every no-retrieval withhold hides a true gate reason from the user. Accepted: the reason stays in the receipt, diagnostic and log; the user text only needs to be true.
* Risk: case chats with case facts but no reference. Amendment: apply only when there is no case id, no retrieved reference and no omitted references, so case chats keep the existing notices.
* Risk: prompt growth hitting the input cap. One sentence only; the existing size guard stays.
* No conflict with a confirmed owner decision. No model-judged check is added.
