# 2026-12-05 Pranav Dhinakar: Streamlit Community Cloud readiness

- Author: Pranav Dhinakar
- Roadmap stage: 3
- AI tools and models used: Claude Code with Claude Sonnet 5.5
  (`claude-sonnet-5-5`)
- Pull request or commit: commit "Add requirements.txt for Streamlit
  Community Cloud and reword offline notice" on `pranav/review-access`
- Reviewed by: pending (Pranav)

## What changed and why

A private hosted copy of `app/streamlit_app.py` on Streamlit Community Cloud
lets the instructor open the app without installing anything. Cloud reads
`requirements.txt` before `pyproject.toml`, so the repo root gains a
`requirements.txt` with the runtime dependencies from `pyproject.toml` (core
plus the `app` extra) and `-e .` so that `import signals` works. No version
pins in `pyproject.toml` changed.

The sidebar notice in offline mode now says the copy has no Databricks
sign-in, shows saved results from earlier live calls and recorded runs, and
that live calls need a Databricks sign-in (see the README). It keeps the
word "Offline". No test asserted the old text.

## What I verified

A fresh clone of the branch, a new Python 3.12 venv and
`pip install -r requirements.txt` only, with no Databricks variables set:
the app served HTTP 200 on localhost, and AppTest opened the three tabs and
ran Analyze on MKT01 (V3, Llama 3.3 70B) with "Source: call cache". Ruff and
`python -m pytest -q` (45 tests) pass in the repo venv.
