# Details issue 2782

* Pin touches one case id only; byte determinism preserved because the pin is pure in (seed, as_of).
* Handoff `offered_at` = as_of minus 5 days 09:00 Europe/London, serialised with offset; `due_at` = offer + 72 h in UTC (matches `demo_handoff_due_seed` window).
* No new staff are added: Aadi Kapoor and Miguel Garcia are live roster names for PM-01 and RC-01.
* Doc seed marks pinned case with gap style `baseline-no-design-no-consent`.
