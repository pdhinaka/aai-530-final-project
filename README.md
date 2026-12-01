# Healthcare Market Intelligence and Strategic Signal Assistant

An LLM workflow that reads healthcare regulatory, payer and market
documents and turns each one into a structured, evidence-grounded strategic
signal for a fictional clinical decision support company, Cascadia Clinical
Decisions. Signals with verified quotes roll up into a weekly brief for
product strategy analysts. AAI-530 Final Project 7.1, Team 7.

## Status

Stages 0 to 2 are complete: data, profile, prompts V1 to V3, pipeline, and a
55-call evaluation. Documentation and presentation (stages 3 and 4) are in
progress. See `docs/ROADMAP.md`.

## Start here (for reviewers)

| To see | Open |
| --- | --- |
| What was built and how well it worked | `docs/PROJECT_DOCUMENTATION.md` |
| Prompts, test cases, evaluation criteria, results, example outputs | `docs/APPENDIX.md` |
| A complete signal produced by the system | `docs/examples/sample_signal_MKT02_v3_70b.json` |
| The weekly brief produced by the system | `docs/examples/weekly_brief_v3_70b.md` |
| Results tables (generated from the committed runs) | `eval/results_eval.csv`, `eval/results_eval_per_doc.csv` |
| Every model call, with raw output and quote checks | `eval/runs/*.jsonl` |
| Why the project looks the way it does | `docs/decisions/`, `docs/devlog/` |

You can review everything without credentials. To reproduce the results
tables and the brief from the committed runs, with no model calls:

```
pip install -e ".[dev]"
python notebooks/02_score_and_brief.py
```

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
| `app/` | Reserved for a demo application (not built) |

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

For model calls from a local machine, copy `.env.example` to `.env` and
fill in your own values, or set `DATABRICKS_CONFIG_PROFILE` to a Databricks
CLI profile. Never commit `.env`.

| Variable | Required | Purpose |
| --- | --- | --- |
| `DATABRICKS_HOST` | For local model calls | Workspace URL |
| `DATABRICKS_TOKEN` | For local model calls | Personal access token |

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
- Human review of unsupported claims and usefulness was not completed.
- Cost is reported in tokens only; token prices were not set.
- Sources are public, but nine are copyrighted press releases stored as
  full text while the repository is private (decision 0002). Replace them
  with URLs and excerpts before making the repository public.
- The demo application in `app/` was not built; the demo runs in the
  notebooks.

## How we work

Branches, pull requests, commits, secrets and the test-set sealing rule are
described in `CONTRIBUTING.md`. Instructions for coding agents, including
the required logging protocol, are in `AGENTS.md`.
