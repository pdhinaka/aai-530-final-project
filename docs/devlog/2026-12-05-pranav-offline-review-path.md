# 2026-12-05 Pranav Dhinakar: Offline review path

- Author: Pranav Dhinakar
- Roadmap stage: 3
- AI tools and models used: Claude Code with Claude Sonnet 5.5
  (`claude-sonnet-5-5`)
- Pull request or commit: commits "Open the Brief tab on the dev-document
  call cache brief" and "Add the offline review path and align status" on
  `pranav/stage3-app`
- Reviewed by: Pranav Dhinakar, 2026-12-05

## What changed and why

The instructor has no Databricks access, so the project has to open and show
real results from a fresh clone. The Brief tab used to open on the
evaluation-run brief, which shows sealed evaluation document text. It now
opens on "Call cache: V3 on Llama 3.3 70B, dev documents"; recorded runs stay
selectable. `tests/test_app_tabs.py` asserts the new default and runs
Analyze on MKT01 offline through Streamlit AppTest.

The README gains a "Review this project" section after the opening
paragraph with the offline commands, what works offline and what needs a
Databricks sign-in, and a marker line for the demo screenshots and video.
`app/README.md` gains a "Without credentials" subsection. The README Status
section and `docs/ROADMAP.md` now agree: end-to-end tests and the
documentation item are ticked with their paths; the Stage 2 handoff note is
not, because `docs/handoff/deepika.md` is still the empty template.

## What I verified

A fresh clone in a scratch directory, a new Python 3.12 venv,
`pip install -e ".[app]"`, no Databricks profile and an empty
`DATABRICKS_CONFIG_FILE`: the server answered HTTP 200 on port 8599 and was
stopped. AppTest opened all three tabs, every Brief option, and ran Analyze
on MKT01 with V3 on 70B: no exception, "Source: call cache", and a socket
guard recorded no network connection. `ruff check .` is clean and
`python -m pytest -q` passes. No model calls were made.
