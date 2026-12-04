# Details: issue 2828 live baseline fix

* `law_timescale_request` returns "" when the bundle states no required timescale, otherwise a sentence listing each stated timescale with its hazard role and asking for one bullet each.
* The request goes after the citation hint so it is the last text the model reads. System prompt `law_instruction` stays.
* No change to `unsupported_claims`, `STATUS_CLAIM`, thresholds, meter or `law_answer`.
