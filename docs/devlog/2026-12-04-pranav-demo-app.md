# 2026-12-04 Pranav Dhinakar: Streamlit demo app

- Author: Pranav Dhinakar
- Roadmap stage: 3
- AI tools and models used: Claude Code with Claude Opus 5.5
  (`claude-opus-5-5`)
- Pull request or commit: commits "Add call cache and run replay for the
  demo app", "Add Streamlit demo app with Analyze, Compare and Brief
  tabs", "Add warmed demo call cache and smoke-test results" and
  "Document the demo app and add the app extra" on `pranav/stage3-app`
- Reviewed by: Pranav Dhinakar, 2026-12-05

## What changed and why

Stage 3 needs one application with a demo interface, and the recording
needs at least five minutes of it running. The app is Streamlit over the
existing `signals` package, with no change to the package.

`app/backends.py` runs one document through `build_messages`,
`call_model`, `parse_signal` and `verify_evidence` directly. It does not
use `pipeline.run_batch`, so a demo writes nothing under `eval/runs/`.
Every live call is saved to `app/demo_cache/`, keyed on backend, model,
prompt version, temperature, max tokens and SHA-256 hashes of the schema
and the system and user messages, so a retake shows the same output with
no call. The Databricks client is `signals.client.get_client()` with
automatic retries off and a 120 s timeout, so one click is at most one
call. Only dev documents and pasted text can be sent; an evaluation
document id raises an error. Pasted text needs a title, which is passed
to `build_brief` for the call (the brief otherwise takes titles from
`data/manifest.csv` only). Without `DATABRICKS_CONFIG_PROFILE` or
`DATABRICKS_HOST` the app runs offline, says so on screen, and serves the
cache or the matching committed run, labeled "recorded run".

`app/streamlit_app.py` has three tabs. Analyze shows the source, the
signal, the schema check, each quote's verifier status, tokens, latency,
and whether the result is a live call, a cache hit or a recorded run.
Compare shows V1 raw output next to the V3 signal for one dev document
from the committed dev runs, `eval/results_eval.csv`, and the MKT01
results for 70B, 8B and the local Qwen 3.5 9B. Brief renders
`build_brief` from any committed run or from the cache.

`eval/smoke/` holds the three MKT01 smoke-test results (Databricks 70B,
Ollama Qwen 3.5 9B with and without thinking) from the demo-path review,
for the Compare tab.

The cache was warmed with eight Databricks calls on 2026-12-04, V3 on the
four dev documents with each model, temperature 0, max tokens 2500
(values from the cache files in `app/demo_cache/`):

| Document | Model | Latency (s) | Input / output tokens | Schema | Quotes | Relevance |
| --- | --- | --- | --- | --- | --- | --- |
| REG01 | Llama 3.3 70B | 14.16 | 4758 / 522 | valid | exact, not_found | High |
| PAY01 | Llama 3.3 70B | 10.92 | 3290 / 404 | valid | exact, exact | High |
| MKT01 | Llama 3.3 70B | 13.63 | 2906 / 457 | valid | exact, exact | High |
| DEC01 | Llama 3.3 70B | 6.68 | 2974 / 315 | valid | exact | Low |
| REG01 | Llama 3.1 8B | 3.66 | 4738 / 437 | valid | exact | High |
| PAY01 | Llama 3.1 8B | 3.58 | 3270 / 457 | valid | exact, exact | High |
| MKT01 | Llama 3.1 8B | 2.8 | 2886 / 317 | valid | not_found | High |
| DEC01 | Llama 3.1 8B | 3.39 | 2954 / 437 | valid | exact, exact | Medium |

Latency is client wall clock and token counts are reported by the
endpoint; both are unaudited. All eight finished with `stop`.

## Files touched

- `app/backends.py` (new)
- `app/streamlit_app.py` (new)
- `app/README.md` (rewritten)
- `app/demo_cache/` (8 new files)
- `eval/smoke/` (3 new files, copied from the demo-path review)
- `tests/test_backends.py` (new)
- `pyproject.toml` (`app` extra with `streamlit`; `app` on the pytest
  path)
- `docs/ROADMAP.md` (stage 3 in progress; demo interface ticked)
- `docs/devlog/2026-12-04-pranav-demo-app.md` (new)

## How it was verified

- `ruff check .`: all checks passed. `python -m pytest`: 31 passed,
  including 10 new offline tests for the cache key, a cache hit with no
  client, the offline miss, the eval-document guard, the pasted-document
  path through the brief, the run loader, and MKT01 served from the
  committed cache with `DATABRICKS_CONFIG_PROFILE` unset.
- `streamlit run app/streamlit_app.py --server.headless true` started;
  `curl -s localhost:8501` returned HTTP 200 and `/_stcore/health`
  returned `ok`; the server was stopped.
- Streamlit's `AppTest` drove the app offline: Analyze on MKT01 with V3
  and 70B showed the cached signal (Market/technology, High, two exact
  quotes, 2906 / 457 tokens, 13.63 s) labeled as a cache hit, with no
  exception; the Brief tab from the 8B cache showed 3 signals ready and
  1 held for analyst review (MKT01, quote not found).
- Rerunning the warm-up with no credentials made 0 calls; all eight
  requests came from the cache.

## AI contribution and human review

Claude Code wrote the app, the tests, the README and this entry, made
the eight Databricks calls, and ran the checks. The design follows the
demo-path review chosen before the build (Streamlit, Databricks 70B V3
with a cache, recorded runs as the fallback). Review by Pranav is
pending.

## Open issues

- MKT01 V3 on 70B gave a different signal today than in the committed
  dev run of 2026-11-23 (opportunity or risk Risk vs Both, 457 vs 503
  output tokens) at temperature 0. The app labels which one is on screen.
- `AGENTS.md` asks for a decision record for design choices; the choice
  of Streamlit and the cached Databricks backend has none yet in
  `docs/decisions/`.
- The `get_client()` docstring and `.env.example` still describe
  `DATABRICKS_HOST` and `DATABRICKS_TOKEN`; `app/README.md` describes the
  CLI profile.
