# configs

One subfolder per company the system is configured for. Company-specific
material lives here, not in code or prompt text: the organization profile,
category taxonomy, relevance rules, source list, brief format and model
settings. Shared grounding and safety rules are not configurable and do not
belong here.

A configuration is frozen before any evaluation labeling for that company.
`cascadia/` holds the configuration for Cascadia Clinical Decisions
(fictional): `profile.md` and `signal_schema.json`. It replaced the
Corvane placeholder (decision 0003).
