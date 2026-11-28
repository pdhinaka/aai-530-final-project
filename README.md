# Healthcare Regulation Surveillance

Healthcare Market Intelligence and Strategic Signal Assistance. An
LLM-enabled market intelligence assistant reads a curated set of healthcare
source documents and turns each relevant development into a structured,
evidence-grounded strategic signal that rolls up into a weekly brief.

## Status

Stage 1 (data, profile, pipeline, V1 and V2) is in progress. See
`docs/ROADMAP.md` for the current stage, its owner and the exit criteria.

## Team

| Name | Stage |
| --- | --- |
| Pranav Dhinakar | Stage 0, repository setup; stage 3, consolidation and end-to-end testing |
| Lashana Narayan | Stage 1, data, profile, pipeline, V1 and V2 prompts |
| Deepika Shrestha | Stage 2, V3 prompt, verifier, evaluation |

All three share stage 4, presentation and submission.

## Repository structure

| Folder | Purpose |
| --- | --- |
| `signals/` | The Python package: schema, model client, verifier, brief |
| `configs/` | Per-company configuration: profile, taxonomy, relevance rules, sources |
| `prompts/` | Versioned prompt files and their changelog |
| `data/` | Source documents and the manifest; `dev/` and sealed `eval/` splits |
| `eval/` | Evaluation code, label files and committed run outputs |
| `app/` | The demo application |
| `notebooks/` | Notebooks that import the `signals` package |
| `tests/` | Automated tests run by CI |
| `docs/` | Roadmap, devlog, decision records, handoff notes, final documentation |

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

Models are served by the USD Databricks workspace through its Foundation
Model APIs (decision 0004): `databricks-meta-llama-3-3-70b-instruct` (main)
and `databricks-meta-llama-3-1-8b-instruct` (comparison). Notebooks run in
the workspace authenticate automatically and need no variables.

For model calls from a local machine, copy `.env.example` to `.env` and
fill in your own values, or set `DATABRICKS_CONFIG_PROFILE` to a Databricks
CLI profile. Never commit `.env`.

| Variable | Required | Purpose |
| --- | --- | --- |
| `DATABRICKS_HOST` | For local model calls | Workspace URL |
| `DATABRICKS_TOKEN` | For local model calls | Personal access token |

## Running the pipeline

In Databricks, add this repository as a Git folder, open
`notebooks/01_run_signals.py`, set the widgets (prompt versions, split,
endpoint) and choose Run all. Each run appends one JSONL file to
`eval/runs/`. The tests and checks below run offline and need no
credentials.

## Running checks

```
ruff check .
python -m pytest
```

## How we work

Branches, pull requests, commits, secrets and the test-set sealing rule are
described in `CONTRIBUTING.md`. Instructions for coding agents, including
the required logging protocol, are in `AGENTS.md`.

## Known limitations

This section is filled in during stage 3.
