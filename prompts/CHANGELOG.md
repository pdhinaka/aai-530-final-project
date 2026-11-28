# Prompt changelog

| Version | Date | Author | Change | Motivating dev-set observation |
| --- | --- | --- | --- | --- |
| v1 | 2026-11-22 | Lashana Narayan | Baseline: analyst role, field list, JSON requested but not enforced, no organization context | None; baseline |
| v2 | 2026-11-22 | Lashana Narayan | Adds the Cascadia profile, field-by-field guidance and an enforced JSON schema | v1 on dev (2026-11-22): 0/4 outputs valid because `affected_products` listed generic items, and the decoy DEC01 was rated High without organization context |
| v3 | 2026-11-22 | Lashana Narayan (drafted ahead of stage 2; Deepika Shrestha reviews as V3 owner) | Adds five grounding rules, a labeled and hedged "Interpretation:", weighing both directions, "Insufficient evidence", "at most Medium" for early-stage items, and observable `monitor_next` items | v2 on dev: edited quote in REG01 (verifier score 0.50), quote not supporting its claim in PAY01, one-sided Opportunity reading in PAY01, vague monitoring items in REG01 and PAY01. See `eval/dev_observations.md` |
