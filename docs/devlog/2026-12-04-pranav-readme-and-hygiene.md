# 2026-12-04 Pranav Dhinakar: README and repository hygiene

- Author: Pranav Dhinakar
- Roadmap stage: 3
- AI tools and models used: Claude Code with Claude Sonnet 5.5
  (`claude-sonnet-5-5`)
- Pull request or commit: commits "Write results CSVs with LF line endings
  so a rerun leaves them unchanged", "Update README and .env.example for
  CLI-profile credentials and the demo app" and "Fix CODEOWNERS, ignore
  swap files and update the roadmap" on `pranav/stage3-app`
- Reviewed by: Pranav Dhinakar, 2026-12-05

## What changed and why

The audit of the repository found statements in the README that no longer
matched the project. The status line now matches `docs/ROADMAP.md`. The
credentials section describes `databricks auth login` and
`DATABRICKS_CONFIG_PROFILE` and says personal access tokens are disabled
at USD; `.env.example` lists the profile variable first and the host and
token pair as an alternative. The human-review limitation now points to
`eval/judge/` and `docs/LLM_JUDGE_REPORT.md`. The README states Python 3.12,
has a Demo app section linking `app/README.md`, and its repository map
lists `app/`, `eval/judge/`, `eval/smoke/` and `docs/archive/`.

`notebooks/02_score_and_brief.py` already opened the CSVs with
`newline=""`, but the csv module's default line terminator is CRLF, so a
rerun still modified both files. The writer now sets `lineterminator="\n"`.
Running the script in this worktree leaves `git status --porcelain` empty
apart from the edit itself.

`.gitignore` gains `*.swp`. `CODEOWNERS` uses `@lnarayan2026` for data,
configs and prompts, `@dshrestha37` for eval, and `@pdhinaka` for the
rest. In the roadmap, stage 0 criteria for CI on main, collaborators and
the first devlog and decision record are ticked; the skeleton criterion
was not checked against `docs/setup/02-repo-spec.md`, so stage 0 stays in
progress.

## What I verified

`ruff check .` passes and `python -m pytest` reports 42 passed. No model
calls were made.
