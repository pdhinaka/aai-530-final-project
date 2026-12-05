# Healthcare Market Intelligence and Strategic Signal Assistant

An LLM workflow that reads healthcare regulatory, payer and market
documents and turns each one into a structured, evidence-grounded strategic
signal for a fictional clinical decision support company, Cascadia Clinical
Decisions. Signals with verified quotes roll up into a weekly brief for
product strategy analysts. AAI-530 Final Project 7.1, Team 7.

## Review this project

Three ways to try the app, quickest first:

1. Hosted copy, no install: [aai-530-cascadia.streamlit.app](https://aai-530-cascadia.streamlit.app). It runs offline on the saved call cache and recorded runs. If nobody has opened it for 12 hours it may show a "wake up" button; click it and wait.
2. GitHub Codespaces, in the browser with nothing installed: the badge below.
3. Local run: the commands below.

![Short screen recording of the app analyzing MKT01 and showing the schema and quote checks](docs/screenshots/demo.gif)

The GIF is cut from a recording with live Databricks calls.
[Full demo video (6:58) and short cut (1:33)](https://github.com/pdhinaka/aai-530-final-project/releases/tag/demo-video)

| | |
| --- | --- |
| ![Analyze tab showing the signal fields for MKT01 with prompt v3 on Llama 3.3 70B](docs/screenshots/01-analyze-signal.png) | ![Analyze tab for REG01 showing a not_found quote and the held-for-review notice](docs/screenshots/02-verifier.png) |
| Analyze: the signal for MKT01 (V3, 70B). | Verifier: schema check and quote statuses for REG01. |
| ![Compare tab showing prompt V1 failing the schema check and V3 passing it on MKT01](docs/screenshots/03-compare.png) | ![Brief tab showing the weekly brief built from the dev-document call cache](docs/screenshots/04-brief.png) |
| Compare: V1 against V3 on MKT01. | Brief: the weekly brief from the call cache. |

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/pdhinaka/aai-530-final-project?quickstart=1)

Opening the badge starts a GitHub Codespace; it uses the opener's free Codespaces hours. The first start takes about 3 to 5 minutes while it installs, and the app then opens in a new browser tab. If the browser blocks the tab, open the Ports tab and click the globe icon on port 8501.

You can review the project without Databricks access. The app opens on
recorded results and needs no credentials. It needs Python 3.12.

```
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[app]"
streamlit run app/streamlit_app.py
```

Offline, Analyze serves the saved call cache for V3 on Llama 3.3 70B and on
Llama 3.1 8B for the dev documents DEC01, MKT01, PAY01 and REG01. Compare
and Brief work fully offline, and every result is labeled as a call cache
result or a recorded run. A new live call or a pasted document needs a
Databricks sign-in (`app/README.md`).

| To see | Open |
| --- | --- |
| What was built and how well it worked | `docs/PROJECT_DOCUMENTATION.md` |
| Prompts, test cases, evaluation criteria, results, example outputs | `docs/APPENDIX.md` |
| A complete signal produced by the system | `docs/examples/sample_signal_MKT02_v3_70b.json` |
| The weekly brief produced by the system | `docs/examples/weekly_brief_v3_70b.md` |
| Results tables (generated from the committed runs) | `eval/results_eval.csv`, `eval/results_eval_per_doc.csv` |
| Every model call, with raw output and quote checks | `eval/runs/*.jsonl` |
| Why the project looks the way it does | `docs/decisions/`, `docs/devlog/` |

To reproduce the results tables and the brief from the committed runs, with
no model calls:

```
pip install -e ".[dev]"
python notebooks/02_score_and_brief.py
```

## Status

Stage 1 (data, profile, prompts V1 and V2, pipeline) is done. Stage 2 (V3,
verifier, 55-call evaluation) is built and committed; its handoff note
(`docs/handoff/deepika.md`) is still an empty template. Stage 3 (demo app,
end-to-end tests, documentation, demo materials, hosted copy and
Codespaces) is done and merged into `main` (pull requests #4, #5 and #6).
Stage 0 is open (the skeleton has not been checked against
`docs/setup/02-repo-spec.md`). Stage 4, the presentation and submission, is
in progress. See `docs/ROADMAP.md`.

## Demo app

`app/` holds a Streamlit demo that takes a document to a signal with
verified quotes and on to the weekly brief. Install, sign-in and run steps
are in [`app/README.md`](app/README.md).

## Team

| Name | Stage |
| --- | --- |
| Pranav Dhinakar | Stage 0, repository setup; stage 3, consolidation, documentation and end-to-end testing |
| Lashana Narayan | Stage 1: organization profile, sources, labels, schema, pipeline, V1 and V2 prompts |
| Deepika Shrestha | Stage 2: V3 review, strict quote verifier, evaluation runs, results, weekly brief |

All three share stage 4, presentation and submission.

## How it works

1. A document from `data/` is inserted into a prompt (`prompts/v1.md` to
   `v3.md`) together with the Cascadia profile
   (`configs/cascadia/profile.md`).
2. A Databricks-hosted Llama model returns one JSON signal: summary,
   category, relevance, rationale, business impact, opportunity or risk,
   affected products, quoted evidence, and what to monitor next. V2 and V3
   enforce the schema in `configs/cascadia/signal_schema.json`.
3. Code validates the JSON and checks every quote against the source text.
4. Every call is logged to `eval/runs/`. Scoring compares category and
   relevance with the human answer key in `eval/labels_final.csv`.
5. High and Medium signals form the weekly brief. Any signal with a quote
   that cannot be verified is held for analyst review.

## Models

| Role | Endpoint |
| --- | --- |
| Main | `databricks-meta-llama-3-3-70b-instruct` (Llama 3.3 70B Instruct) |
| Comparison | `databricks-meta-llama-3-1-8b-instruct` (Llama 3.1 8B Instruct) |

Both are open-weight models served by the USD Databricks Foundation Model
APIs (decision 0004). Temperature 0, at most 2,500 output tokens.

## Repository structure

| Path | Purpose |
| --- | --- |
| `signals/` | Python package: `data.py` (paths and loading), `client.py` (Databricks model calls), `schema.py` (JSON parsing and validation), `verifier.py` (quote checks), `pipeline.py` (prompt building, batch runs, logging), `scoring.py` (scores against the answer key), `brief.py` (weekly brief) |
| `configs/cascadia/` | Organization profile (categories, relevance scale) and output schema |
| `prompts/` | Prompt versions V1 to V3 and `CHANGELOG.md` |
| `data/` | `manifest.csv` and extracted text: `dev/` (4 documents) and sealed `eval/` (11) |
| `eval/` | Labels, labeling guide, dev-set observations, run IDs, results tables, and `runs/` |
| `notebooks/01_run_signals.py` | Runs prompt versions over a split and logs every call (Databricks) |
| `notebooks/02_evaluation_deepika.ipynb` | Deepika Shrestha's evaluation notebook as recorded: labeling, agreement, sealing, the 55 evaluation calls, strict quote check, claim grounding, error taxonomy. It ran against her Databricks copy of the project, not this repository layout. |
| `notebooks/02_score_and_brief.py` | Scores the committed evaluation runs and writes the results tables and weekly brief |
| `docs/` | Documentation, appendix, examples, roadmap, decisions, devlog, handoff notes |
| `tests/` | Offline tests run by CI |
| `app/` | Streamlit demo application and its call cache (`app/README.md`) |
| `eval/judge/` | Human ratings used to check the LLM judge (`docs/LLM_JUDGE_REPORT.md`) |
| `eval/smoke/` | Single-document smoke-test outputs from the Databricks and Ollama backends |
| `docs/archive/` | Archived working files from teammates |

## Setup

### Conda

```
conda env create -f environment.yml
conda activate aai530-final
pip install -e ".[dev]"
```

### venv

```
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

On Windows, activate with `.venv\Scripts\activate` instead of the `source`
line.

## Environment variables

Only needed for new model calls. Notebooks run in the Databricks workspace
authenticate automatically and need no variables.

Personal access tokens are disabled in the University of San Diego
workspace. For model calls from a local machine, sign in with the
Databricks CLI and name the profile it creates:

```
databricks auth login --host <workspace URL>
```

Copy `.env.example` to `.env`, set `DATABRICKS_CONFIG_PROFILE` to that
profile name, or export it in the shell. Never commit `.env`.

| Variable | Required | Purpose |
| --- | --- | --- |
| `DATABRICKS_CONFIG_PROFILE` | For local model calls | Databricks CLI profile name |
| `DATABRICKS_HOST` and `DATABRICKS_TOKEN` | Alternative | Workspace URL and personal access token, only where tokens are allowed |

## Running new model calls

In Databricks, add this repository as a Git folder, open
`notebooks/01_run_signals.py`, set the widgets (prompt versions, split,
endpoint) and choose Run all. Each run appends one JSONL file to
`eval/runs/`. Do not run prompts against the `eval` split while revising
them (`CONTRIBUTING.md`).

## Running checks

```
ruff check .
python -m pytest
```

## Results in brief

On the 11 evaluation documents (`docs/PROJECT_DOCUMENTATION.md`, section 8):

- V1 produced no schema-valid output; V2 and V3 produced valid output on
  11/11 and the correct category on 11/11.
- Relevance matched the human key on 7 or 8 of 11 for the 70B model and 5
  of 11 for the 8B model. Most misses rated a Medium document High.
- Deepika Shrestha's strict checker found every V2 and V3 quote in its
  source. The repository checker flags three V3 70B quotes that were
  reformatted or shortened; their signals are held for analyst review in
  the brief.

## Known limitations

- Small sample: 11 evaluation documents, so one document is about nine
  percentage points. Differences of one or two documents are noise.
- Relevance is over-rated when a document mentions prior authorization or
  a named competitor. Treat the model's High as a starting point.
- The quote checker proves a quote exists in the source, not that it
  supports its claim; the repository checker also rejects some faithful
  passages whose formatting differs.
- Temperature 0 did not give identical results across repeated runs.
- Human review covers 44 blind ratings, and the LLM judge is a
  second opinion, not ground truth. See `eval/judge/` and
  `docs/LLM_JUDGE_REPORT.md`.
- Cost is reported in tokens only; token prices were not set.
- Sources are public, but nine are copyrighted press releases stored as
  full text while the repository is private (decision 0002). Replace them
  with URLs and excerpts before making the repository public.

## How we work

Branches, pull requests, commits, secrets and the test-set sealing rule are
described in `CONTRIBUTING.md`. Instructions for coding agents, including
the required logging protocol, are in `AGENTS.md`.
