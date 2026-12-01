# 2026-11-30 Lashana Narayan: Merge evaluation runs, appendix, README and documentation

- Author: Lashana Narayan
- Roadmap stage: 2 and 3 (supporting work from the stage 1 owner, at the
  team's request)
- AI tools and models used: Claude Code (Claude Opus 5.5,
  `claude-opus-5-5`)
- Pull request or commit: branch `lashana/appendix` (to be filled in)

## What changed and why

Deepika Shrestha's evaluation (2026-11-28) existed only in her Databricks
folder and as three files on her branch. This change brings it into the
repository and fills in the documentation that depended on it.

- Evaluation runs: the five run files listed in her
  `results/deepika/eval_run_ids.json` were exported from
  `Final_Project_Deepika/results/runs/` and committed unchanged to
  `eval/runs/`. Their IDs are in `eval/eval_run_ids.json`. Her prompt and
  profile files were compared with this repository's (line endings
  ignored) and are identical.
- Her notebook is committed unchanged as
  `notebooks/02_evaluation_deepika.ipynb` (byte-identical to
  `AAI530_Team7_Signal_Evaluation_clean.ipynb` on her branch). It is
  excluded from ruff because it is kept as recorded. It runs against her
  Databricks copy of the project; running it against this repository would
  rewrite `eval/labels_deepika.csv` and `eval/labels_final.csv`.
- New repository-native scoring: `signals/scoring.py`, `signals/brief.py`,
  `notebooks/02_score_and_brief.py` and `tests/test_scoring.py`. The
  notebook scores the committed runs against `eval/labels_final.csv`
  (MKT03 High) and writes `eval/results_eval.csv`,
  `eval/results_eval_per_doc.csv` and
  `docs/examples/weekly_brief_v3_70b.md`.
- `docs/examples/sample_signal_MKT02_v3_70b.json`: one full signal from the
  V3 70B evaluation run.
- `docs/APPENDIX.md`: prompts, test cases, evaluation criteria, dev and
  evaluation results, and three example outputs.
- `docs/PROJECT_DOCUMENTATION.md`: section 8 evaluation results,
  re-scored, with the interpretation and recommendation from Deepika's
  report updated for the agreed answer key; new limitations; section 11
  tools and three examples of AI suggestions the team changed or
  rejected; new recommendations.
- `README.md`: rewritten with a reviewer guide, how it works, models,
  file descriptions, results and known limitations.
- `docs/ROADMAP.md`: stage 1 done; stage 2 in progress with exit criteria
  ticked except Deepika's handoff note.

Findings while re-scoring:

- With MKT03 as High, every relevance count is one lower than in
  Deepika's report (for example v3 70B 7/11, not 8/11).
- The repository quote checker rejects three v3 70B quotes (REG02, DEC03,
  MKT04) that Deepika's strict checker accepts. All three are faithful
  passages with different formatting or an ellipsis; none is invented.
  Both results are reported.

## Files touched

Added: `eval/runs/20261128T*.jsonl` (5 files), `eval/eval_run_ids.json`,
`eval/results_eval.csv`, `eval/results_eval_per_doc.csv`,
`notebooks/02_evaluation_deepika.ipynb`, `notebooks/02_score_and_brief.py`,
`signals/scoring.py`, `signals/brief.py`, `tests/test_scoring.py`,
`docs/APPENDIX.md`, `docs/examples/`, this entry.

Changed: `README.md`, `docs/PROJECT_DOCUMENTATION.md`, `docs/ROADMAP.md`,
`pyproject.toml`.

## How it was verified

- `python notebooks/02_score_and_brief.py` printed, for v1/v2/v3/v3
  repeat/v3 8B, relevance exact 0/11, 7/11, 7/11, 8/11, 5/11, and
  consistency 10/11 with MKT04 changed. These match an independent
  re-scoring script run earlier in the session.
- Every quoted model output in the appendix was checked against the run
  files by script, and the two source quotes against `data/dev/REG01.txt`.
- `ruff check .` printed `All checks passed!`; `python -m pytest` printed
  `21 passed`.

## AI contribution and human review

Claude Code exported and compared the files, wrote the scoring and brief
code and tests, re-scored the runs, and drafted the appendix, README,
documentation changes and this entry. Lashana Narayan asked for each piece
of work and confirmed MKT03 as High.

To be completed by Lashana Narayan after review:

## Open issues

- Deepika's reconciliation cell in her notebook records MKT03 as "Medium"
  (reconciled 2026-11-28). The team's agreed label is High. Deepika should
  confirm and, if she agrees, note it in her handoff.
- VERIFY items in the documentation: Deepika's AI tools, her confirmation of
  the quote-checker example, the model for the 2026-11-22 work, and the
  REG03 grounding flag.
- The human review sheet (44 signals) has no ratings.
- Deepika's handoff note and devlog entry for stage 2.
- Her branch still has three files at the repository root; once this is
  merged they are duplicates and the branch can be closed.
