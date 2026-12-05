# 2026-12-04 Pranav Dhinakar: demo recording and cache directory override

- Author: Pranav Dhinakar
- Roadmap stage: 3
- AI tools and models used: Claude Code with Claude Opus 5.5
  (`claude-opus-5-5`); Playwright 1.63.0 (Python, Chromium revision 1243)
  to drive the app and record it; ffmpeg 9.0.1 to edit and encode the
  video
- Pull request or commit: commit "Allow the demo app's call cache
  directory to be overridden" on `pranav/stage3-app`
- Reviewed by: Pranav Dhinakar, 2026-12-05

## What changed and why

The demo video needed live Databricks calls on screen. With the committed
cache in `app/demo_cache/`, every dev-document request on V3 is a cache
hit, so the app would never make a call. `app/backends.py` now reads an
optional `APP_CACHE_DIR` environment variable and uses it as the call
cache directory; without it the default stays `app/demo_cache/`. Pointing
it at an empty directory outside the repository makes each request a
live call and leaves the committed cache untouched.

The recording was made outside the repository. The app ran from the
repository root with `APP_CACHE_DIR` set to an empty directory, and
Playwright drove Chromium at 1920x1080 through the Analyze, Compare and
Brief tabs with captions injected into the page. A rehearsal pass ran
first against the committed cache, which made no calls. The recorded
take made three Databricks calls, V3 on Llama 3.3 70B for dev documents
MKT01, REG01 and PAY01 (values from the cache files the app wrote):

| Document | Latency (s) | Input / output tokens | Quotes | Relevance |
| --- | --- | --- | --- | --- |
| MKT01 | 7.24 | 2906 / 454 | exact, exact | High |
| REG01 | 9.21 | 4758 / 549 | exact, not_found | High |
| PAY01 | 7.33 | 3290 / 383 | exact | High |

All three passed the schema check and finished with `stop`. Latency is
client wall clock and token counts are reported by the endpoint; both are
unaudited. No evaluation document was sent and no Ollama call was made.
The video, the recording scripts and these cache files are not in the
repository.

## Files touched

- `app/backends.py` (`cache_dir_from_env`, `DEFAULT_CACHE_DIR`)
- `app/README.md` (one sentence on `APP_CACHE_DIR`)
- `tests/test_backends.py` (new offline test of the override)
- `docs/devlog/2026-12-04-pranav-demo-recording.md` (new)

## How it was verified

- `ruff check .`: all checks passed. `python -m pytest`: 43 passed,
  including the new test that the default is used when the variable is
  unset or blank and that a set value is used as given.
- Before the recorded take, the app's Brief tab on "Call cache: V3 on
  Llama 3.3 70B, dev documents" reported no records, which confirmed the
  app was reading the empty directory, and the sidebar showed the live
  toggle with no offline warning.
- During the take, each result was labeled "Source: live call to
  Databricks, just now." in the app, and the three cache files appeared
  in the override directory. The committed cache was unchanged
  (`git status` showed no change under `app/demo_cache/`).

## AI contribution and human review

Claude Code wrote the override, the test, the README sentence and this
entry, wrote the recording scripts, made the three Databricks calls
through the app, and edited the video. Review by Pranav is pending.

## Open issues

- Output varied at temperature 0 again. The live calls differ from the
  committed cache for the same requests: MKT01 454 vs 457 output tokens;
  REG01 549 vs 522 output tokens, with the not_found quote scoring 0.782
  vs 0.498; PAY01 one quote vs two. The live MKT01 signal reads Risk,
  while the committed V3 dev run shown in Compare reads Both.
- Streamlit's headless server listens on all network interfaces by
  default; a recording session should pass `--server.address localhost`.
