# app

Streamlit demo of the signals pipeline (stage 3, Pranav Dhinakar). It
takes a healthcare market document to a structured signal with verified
evidence quotes, and from there to the weekly brief.

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/pdhinaka/aai-530-final-project?quickstart=1)
The first start takes about 3 to 5 minutes, then the app opens in a new tab; if blocked, click the globe icon on port 8501 in the Ports tab. It uses the opener's free Codespaces hours.

Hosted copy, no install: https://aai-530-cascadia.streamlit.app (offline mode; may need a "wake up" click after 12 idle hours).

## Install

From the repository root, in a Python 3.12 environment:

```
pip install -e ".[app]"
```

Add `dev` (`pip install -e ".[dev,app]"`) to run the tests.

## Sign in to Databricks

Personal access tokens are disabled in the University of San Diego
workspace, so the app authenticates through a Databricks CLI profile:

```
databricks auth login --host <workspace URL>
```

The login writes a profile to `~/.databrickscfg`. Name it in the
environment, either in `.env` at the repository root or in the shell:

```
export DATABRICKS_CONFIG_PROFILE=<profile name>
```

## Run

```
streamlit run app/streamlit_app.py
```

The app opens on `http://localhost:8501` with three tabs.

- Analyze: pick a dev document or paste a document with a title, choose
  the prompt version and model, and run. The page shows the source text,
  the signal, the schema check, each evidence quote's verifier status,
  tokens, latency, and whether the result came from a live call, the call
  cache or a recorded run. Evaluation documents cannot be sent from the
  app.
- Compare: V1 raw output next to the V3 signal for one dev document, from
  the committed dev runs; the evaluation results table; and Llama 3.3 70B,
  Llama 3.1 8B and the local Qwen 3.5 9B on dev document MKT01.
- Brief: the weekly brief built with `signals.brief.build_brief` from a
  committed run or from the call cache, including its "Needs analyst
  review" section.

## Without credentials

Install with `pip install -e ".[app]"` in a Python 3.12 venv and run
`streamlit run app/streamlit_app.py`; no sign-in is needed. Analyze serves
the call cache for V3 on Llama 3.3 70B and Llama 3.1 8B on DEC01, MKT01,
PAY01 and REG01. Compare and Brief read committed runs and the cache. Each
result says whether it is a call cache result or a recorded run. New live
calls and pasted documents need a Databricks sign-in.

## Offline mode

Without `DATABRICKS_CONFIG_PROFILE` or `DATABRICKS_HOST` the app runs
offline and says so on screen. Analyze then serves the call cache and,
for a request that is not cached, the matching committed run in
`eval/runs/`, labeled "recorded run". With credentials, the sidebar
toggle turns live calls off for the same behavior.

## Call cache

Every live call is saved to `app/demo_cache/` as
`<doc_id>_<version>_<model>_<hash>.json`. The key covers the backend,
model, prompt version, temperature, max tokens, and SHA-256 hashes of the
schema and the system and user messages, so a change to the prompt, the
profile or the document makes a new key. A cached request is served with
no call. The committed cache holds V3 on both models for the four dev
documents. Set `APP_CACHE_DIR` to another directory to use it as
the cache instead, for example an empty one to force live calls. The app calls the package's steps directly and never
`pipeline.run_batch`, so it writes nothing under `eval/runs/`.

`eval/smoke/` holds the Databricks and Ollama smoke tests on MKT01 that
the Compare tab reads. Token counts and latency in the app are reported by
the serving endpoint or measured at the client and are unaudited.
