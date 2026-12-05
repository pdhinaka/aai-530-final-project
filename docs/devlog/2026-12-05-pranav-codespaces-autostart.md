# 2026-12-05 Pranav Dhinakar: Codespaces autostart

- Author: Pranav Dhinakar
- Roadmap stage: 3
- AI tools and models used: Claude Code with Claude Sonnet 5.5
  (`claude-sonnet-5-5`)
- Pull request or commit: commits on `pranav/review-access`
- Reviewed by: pending (Pranav)

## What changed and why

The first Codespace opened to a blank editor and then the code, with no app
window. `.devcontainer/devcontainer.json` now sets `waitFor` to
`postCreateCommand` so the editor waits for the install, and a
`postStartCommand` starts Streamlit in the background with `nohup ... &`
(log in `/tmp/streamlit.log`), replacing `postAttachCommand`. Port 8501
(label "Demo app") uses `onAutoForward: openBrowser`. The README "Review this
project" section and `app/README.md` say the first start takes about 3 to 5
minutes and where to click if the browser blocks the tab.

## References read

- https://containers.dev/implementors/json_reference/ : confirms `waitFor`,
  `postStartCommand` (runs each time the container starts) and
  `openBrowser`. It does not address background processes or comments in
  lifecycle commands, so the command uses plain `nohup ... &` and the file has
  no comments.
- https://docs.github.com/en/codespaces/developing-in-a-codespace/forwarding-ports-in-your-codespace
  : only shows `label` in `portsAttributes`; it does not cover
  `onAutoForward` or lifecycle commands. A search for a page on automatic
  port forwarding options returned 404.

## What I verified

Fresh clone of the branch in a scratch directory, new Python 3.12 venv, no
Databricks profile and an empty `DATABRICKS_CONFIG_FILE`: the install
command ran, the postStart command (with `--server.address localhost`)
returned in under a second, HTTP 200 on port 8501 after 2 seconds and
`/_stcore/health` returned `ok`; the server was then stopped. A real
Codespace is untested until it is opened once after the push. No model calls
were made.
