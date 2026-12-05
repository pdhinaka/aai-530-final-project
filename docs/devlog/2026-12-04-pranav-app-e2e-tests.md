# 2026-12-04 Pranav Dhinakar: End-to-end tests for the demo app

- Author: Pranav Dhinakar
- Roadmap stage: 3
- AI tools and models used: Claude Code with Claude Sonnet 5.5
  (`claude-sonnet-5-5`)
- Pull request or commit: "Add offline end-to-end tests for the demo app"
  on `pranav/stage3-app`
- Reviewed by: Pranav Dhinakar, 2026-12-05

## What changed and why

`tests/test_app_e2e.py` checks the path the recording uses, offline from
the committed call cache. For each of the four dev documents the cached V3
70B result parses, passes the schema check, and its saved quote statuses
equal a fresh `verify_evidence` run. The REG01 result, which has a
`not_found` quote, is held under "Needs analyst review" by `build_brief`,
and a fully verified signal is not. A pasted document with a title is
served from the cache and reaches the brief under its own title; an unseen
pasted document is refused offline. The cache keys match what
`cache_key` computes today, and the Compare data (V1 and V3 dev runs, the
results table, `eval/smoke/`) loads. The tests remove
`DATABRICKS_CONFIG_PROFILE` and `DATABRICKS_HOST` and pass no client
factory, so a miss fails instead of calling a model.

No app code changed.

## Files touched

- `tests/test_app_e2e.py` (new)
- `docs/devlog/2026-12-04-pranav-app-e2e-tests.md` (new)

## How it was verified

- `ruff check .`: all checks passed. `python -m pytest`: 42 passed.
- `streamlit run app/streamlit_app.py --server.headless true` with no
  Databricks variables: `curl -s localhost:8501` returned HTTP 200 and
  `/_stcore/health` returned `ok`; the server was stopped.
- No live model calls were made.

## AI contribution and human review

Claude Code wrote the tests and this entry. Review by Pranav is pending.

## Open issues

None from the tests. Observations from the demo run are in
`reports/06-demo-run.md` in the hub project.
