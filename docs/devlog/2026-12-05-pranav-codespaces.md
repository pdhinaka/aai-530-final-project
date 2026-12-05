# 2026-12-05 Pranav Dhinakar: Codespaces devcontainer

- Author: Pranav Dhinakar
- Roadmap stage: 3
- AI tools and models used: Claude Code with Claude Sonnet 5.5
  (`claude-sonnet-5-5`)
- Pull request or commit: commits "Add a Codespaces devcontainer and badge"
  and this entry on `pranav/stage3-app`
- Reviewed by: Pranav Dhinakar, 2026-12-05

## What changed and why

The instructor can open the app in a browser without installing anything.
`.devcontainer/devcontainer.json` uses the Python 3.12 devcontainer image,
runs `pip install -e ".[app]"` on create, starts Streamlit headless on
attach, forwards port 8501 as "Demo app" and opens it as a preview. It holds
no secrets and no Databricks settings, so the app runs offline. The README
"Review this project" section and `app/README.md` gain an "Open in GitHub
Codespaces" badge with one sentence on what happens.

## What I verified

A fresh clone in a scratch directory, a new Python 3.12 venv, no Databricks
profile and an empty `DATABRICKS_CONFIG_FILE`: the install command and the
start command (with `--server.address localhost`) answered HTTP 200 and the
server was stopped. The Codespace itself is untested until it is opened once
after the push. No model calls were made.
