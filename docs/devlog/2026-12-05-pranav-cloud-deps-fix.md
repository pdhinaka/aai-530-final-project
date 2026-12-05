# 2026-12-05 Pranav Dhinakar: Streamlit Cloud dependency file fix

- Author: Pranav Dhinakar
- Roadmap stage: 3
- AI tools and models used: Claude Code with Claude Sonnet 5.5
  (`claude-sonnet-5-5`)
- Pull request or commit: branch `pranav/cloud-deps-fix`, commit "Move Cloud
  requirements to app/ and make the app importable without install"
- Reviewed by: pending (Pranav)

## What changed and why

The first Streamlit Community Cloud build failed. The repo root holds both
`environment.yml` (the conda skeleton the README setup relies on) and
`requirements.txt`. Cloud ranks `environment.yml` above `requirements.txt`
at the same level, so it built a bare conda environment with only Python and
pip and never installed the runtime dependencies. Cloud looks first in the
entrypoint file's directory, then at the repo root, so a dependency file in
`app/` takes precedence.

`requirements.txt` moved to `app/requirements.txt` (`git mv`). The `-e .`
line is removed, because a relative local install path is unreliable under
Cloud's installer. The third-party dependencies are unchanged and match the
core dependencies in `pyproject.toml` plus the `app` extra. Without the
install, `import signals` would fail, so `app/streamlit_app.py` now adds the
repository root to `sys.path` before importing `backends` or `signals`.
`environment.yml`, `pyproject.toml` and the READMEs are unchanged; no README
line named the root `requirements.txt`. The earlier devlog entry
`2026-12-05-pranav-streamlit-cloud-ready.md` is left as written.

## Files touched

- `app/requirements.txt` (moved from `requirements.txt`, `-e .` removed)
- `app/streamlit_app.py` (repo root added to `sys.path`)
- `docs/devlog/2026-12-05-pranav-cloud-deps-fix.md` (this entry)

## How it was verified

A fresh clone of the branch, `uv venv --python 3.12` and
`uv pip install -r app/requirements.txt` only (the project was not
installed), with `DATABRICKS_CONFIG_PROFILE` and `DATABRICKS_HOST` unset and
`DATABRICKS_CONFIG_FILE` pointing to an empty file. From the clone root,
`streamlit run app/streamlit_app.py` returned HTTP 200 on `/` and `ok` from
`/_stcore/health`. AppTest ran without exception, the sidebar warning began
with "Offline", and Analyze on MKT01 with V3 and Llama 3.3 70B showed
"Source: call cache." In the repo venv, `ruff check .` passes and
`python -m pytest -q` passes (45 tests).

## AI contribution and human review

Claude drafted the change, ran the checks and wrote this entry. Pranav is to
confirm the cause described above (Cloud's file precedence), which is taken
from Cloud's documentation and has not been confirmed by a successful Cloud
build yet.

## Open issues

Whether Cloud now picks `app/requirements.txt` over the root
`environment.yml` is confirmed only by redeploying. If it still builds a
conda environment, the fallback is to rename or remove the root
`environment.yml`, which the README setup depends on, so that needs a team
decision.
