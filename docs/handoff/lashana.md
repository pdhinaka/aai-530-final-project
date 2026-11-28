# Handoff: stage 1, Lashana Narayan

- Date: 2026-11-27
- Stage: 1
- Next owner: Deepika Shrestha

## What I built

- Organization profile for Cascadia Clinical Decisions (fictional):
  `configs/cascadia/profile.md`, with products, customers, priorities,
  competitors, the relevance scale and the three categories.
- Output schema with nine required fields:
  `configs/cascadia/signal_schema.json`.
- 15 public source documents: `data/manifest.csv`, with text in
  `data/dev/` (4) and the sealed `data/eval/` (11).
- Prompts V1 and V2, and a V3 draft: `prompts/`, logged in
  `prompts/CHANGELOG.md`.
- The `signals` package: loading (`data.py`), Databricks model client
  (`client.py`), schema check (`schema.py`), quote verifier
  (`verifier.py`) and batch runner with JSONL logging (`pipeline.py`).
  Offline tests are in `tests/`.
- Run notebook: `notebooks/01_run_signals.py`.
- Dev-set runs for V1, V2 and V3 on Llama 3.3 70B: `eval/runs/`, with the
  iteration log in `eval/dev_observations.md`.
- Evaluation labels: `eval/labels.csv` (Lashana Narayan),
  `eval/labels_deepika.csv` (Deepika Shrestha) and the reconciled, frozen
  answer key `eval/labels_final.csv`.
- Draft project plan and documentation: `docs/PROJECT_PLAN.md`,
  `docs/PROJECT_DOCUMENTATION.md`.

## How to run it

Add the repository to the USD Databricks workspace as a Git folder, open
`notebooks/01_run_signals.py`, set `versions`, `split` and `endpoint`, and
choose Run all. Offline checks: `ruff check .` and `python -m pytest`.

## Decisions I made and why

- [0003](../decisions/0003-cascadia-organization-profile.md): Cascadia
  profile replaces the Corvane placeholder.
- [0004](../decisions/0004-databricks-llama-models.md): Llama models on
  Databricks, because Claude is not available in the workspace.
- [0005](../decisions/0005-categories-and-dataset.md): three categories by
  who acted, and 15 documents.
- Full-text storage of all 15 documents follows Pranav Dhinakar's
  [0002](../decisions/0002-source-text-storage.md). Non-government text
  must be replaced by URL and excerpt before the repository goes public.

## Known issues and limitations

- V3 still produced the edited REG01 quote (verifier score 0.50). Prompt
  rules alone do not guarantee verbatim quotes; the verifier flags them.
- Labels are not blind: the labeler also selected the documents, and the
  doc IDs reveal the intended category.
- DEC03 (Kaiser Permanente building medical offices) is a close call on
  category; see the note in `eval/labels.csv`.
- REG02 comes from an Internet Archive copy of the DHCS PDF.
- The local checks ran on Python 3.13; CI uses 3.12.

## What the next stage needs to know

- `eval/labels_final.csv` is frozen. The labelers agreed on 6 of 11
  documents before reconciliation (category 10 of 11, relevance 7 of 11);
  report this as inter-labeler agreement.
- V3 and the quote verifier are stage 2 items that already exist as
  drafts. Review them on the dev set. Any change becomes a new prompt
  version (v4) in `prompts/CHANGELOG.md`, because V3 has dev runs.
- `signals.data.load_labels()` reads the answer key, and
  `signals.pipeline.load_runs()` reads the committed runs for scoring.
- Planned evaluation runs: V1, V2 and V3 on 70B; V3 again on 70B for
  consistency; V3 on 8B (about 55 calls).
