# 2026-11-25 Lashana Narayan: Stage 1 pipeline, data and move into the repository

- Author: Lashana Narayan
- Roadmap stage: 1
- AI tools and models used: Claude Code (Claude Opus 5.5,
  `claude-opus-5-5`, for the 2026-11-25 repository move; the model used for
  the 2026-11-22 work is VERIFY). The pipeline itself calls Llama 3.3 70B
  on Databricks.
- Pull request or commit: branch `lashana/stage1-pipeline` (to be filled
  in)

## What changed and why

Stage 1 work was built on 2026-11-22 in the USD Databricks workspace
(`/Users/lnarayan@sandiego.edu/530: LLM/Final Project`) and moved into
this repository on 2026-11-25 to fit the skeleton's layout.

- Organization profile: Cascadia Clinical Decisions replaces the Corvane
  placeholder (decision 0003).
- Models: Llama 3.3 70B and 3.1 8B on Databricks instead of the Anthropic
  API (decision 0004). `pyproject.toml` and `.env.example` were updated to
  match.
- Scope: three categories by who acted and 15 documents, 4 dev and 11 eval
  (decision 0005).
- Data: `data/manifest.csv` in the skeleton's column format, text in
  `data/dev/` and `data/eval/`. All 15 documents are stored as full text
  under Pranav Dhinakar's decision 0002, with the `license` values it
  defines.
- Prompts V1 and V2, plus a V3 draft written from the V2 dev-set problems.
  All three are logged in `prompts/CHANGELOG.md`.
- The `signals` package (data, client, schema, verifier, pipeline), the
  run notebook and offline tests.
- Dev-set runs (V1, V2, V3 on 70B) copied unchanged into `eval/runs/`.
- Labels: `eval/labels.csv` (Lashana Narayan) and
  `eval/labels_deepika.csv` (Deepika Shrestha, copied from the Databricks
  workspace). On 2026-11-27 they were reconciled into
  `eval/labels_final.csv`: 6 of 11 agreed; MKT03 relevance changed to
  High; DEC03 category and PAY03, PAY04 and MKT04 relevance kept Lashana
  Narayan's labels. `eval/labeling_guide.md` restates the profile
  definitions the labels used.
- Draft plan and documentation in `docs/`, with paths updated to the new
  layout.

## Files touched

Added: `configs/cascadia/`, `prompts/v1.md` to `v3.md`, `signals/data.py`,
`client.py`, `schema.py`, `verifier.py`, `pipeline.py`,
`notebooks/01_run_signals.py`, `data/dev/*.txt`, `data/eval/*.txt`,
`eval/labels*.csv`, `eval/labeling_guide.md`, `eval/dev_observations.md`,
`eval/runs/*.jsonl` (3 dev runs), `tests/test_data.py`,
`tests/test_schema.py`, `tests/test_verifier.py`, `docs/PROJECT_PLAN.md`,
`docs/PROJECT_DOCUMENTATION.md`, decisions 0003 to 0005, this entry.

Changed: `data/manifest.csv`, `prompts/CHANGELOG.md`, `README.md`,
`configs/README.md`, `data/README.md`, `docs/ROADMAP.md`,
`docs/handoff/lashana.md`, `pyproject.toml`, `.env.example`.

Removed: `configs/corvane/`, `data/dev/.gitkeep`.

## How it was verified

- 2026-11-22: V1, V2 and V3 ran on the dev set as Databricks jobs.
  Results are in `eval/runs/` and summarized in `eval/dev_observations.md`.
- 2026-11-25, in a local venv on Python 3.13.12 (Python 3.12 was not
  installed): `ruff check .` (ruff 0.17.6) printed `All checks passed!`,
  and `python -m pytest` printed `18 passed`.
- `eval/labels_final.csv` differs from `eval/labels.csv` only in MKT03
  relevance, the labeler column and the reconciliation notes.
- The moved notebook has not yet been run from a Databricks Git folder.
  VERIFY after the branch is pushed.

## AI contribution and human review

Claude Code drafted the revised plan, the Cascadia profile (from Lashana
Narayan's interview answers), the source selection and downloads, the
manifest, the schema, prompts V1 to V3, the code, the notebook, the
dev-set observations, the documentation draft, the first draft of the
evaluation labels, and this move into the repository. Lashana Narayan
chose the hybrid fictional company, the three categories, the
15-document scope, the Llama models and full-text storage, and reviewed
and finalized the evaluation labels.

To be completed by Lashana Narayan after review (confirm or correct the
sentences above, and add what was changed or rejected):

## Open issues

- Before the repository goes public, replace non-public-domain text with
  URL and excerpt (decision 0002).
- The notebook needs a test run from a Databricks Git folder.
- `CODEOWNERS` still has the `@LASHANA_GITHUB` placeholder.
