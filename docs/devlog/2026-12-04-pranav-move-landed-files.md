# 2026-12-04 Pranav Dhinakar: Move landed evaluation files to their repo paths

- Author: Pranav Dhinakar
- Roadmap stage: none
- AI tools and models used: Claude Code with Claude Sonnet 5.5 and Claude Opus 5.5
  (`claude-sonnet-5-5`, `claude-opus-5-5`)
- Pull request or commit: "Move landed evaluation files to their repo paths"
  on `pranav/stage3-app`
- Reviewed by: Pranav Dhinakar, 2026-12-05

## What changed and why

The `Deepika-Shrestha` branch was merged as it was (6c5786a), which put
eight of her files at the repository root with spaces and `(1)` in the
names. They now sit at the paths in report 03 section 6. Content is
unchanged; every move is a `git mv`.

- `notebooks/02_evaluation_deepika.ipynb` is now the corrected 2 Dec
  notebook (`..._12022026_comments_corrected.ipynb`). The 28 Nov version
  stays in git history.
- `LLM_as_Judge_Rating_Sheet.ipynb` is `notebooks/03_llm_judge_deepika.ipynb`.
- `rating_sheet_rated_final_12032026.csv` is `eval/judge/human_ratings_ds.csv`.
- `summary_report_2026-12-03.md` is `docs/LLM_JUDGE_REPORT.md`.
- The 28 Nov report (.md and .docx), the 2 Dec .docx and
  `rating_sheet_rated_DS12022016.csv` are in `docs/archive/deepika/`
  with spaces and `(1)` removed from the names.
- `AAI530_Team7_Signal_Evaluation_clean.ipynb` was byte-identical
  (`cmp`) to `notebooks/02_evaluation_deepika.ipynb` as of 2f42c5e and was
  removed with `git rm`.

Path edits, only where a moved file is named: the human-ratings file name
in `docs/LLM_JUDGE_REPORT.md` (two places) and the source-notebook line,
and the same file's path in one markdown cell of
`notebooks/03_llm_judge_deepika.ipynb`. No numbers or other wording
changed. Code cells and outputs of both notebooks are untouched, so the
judge notebook's code still reads `rating_sheet_rated_final_12032026.csv`
from its Databricks `results/deepika/` folder.

## Files touched

The eight moved files, the removed clean notebook, `docs/LLM_JUDGE_REPORT.md`
and `notebooks/03_llm_judge_deepika.ipynb`.

## How it was verified

`git ls-files | grep -E ' |\(1\)'` prints nothing. `ruff check .` passes.
`python -m pytest` passes (31 tests).

## AI contribution and human review

Claude Code ran the moves and the path edits. Pranav reviews.

## Open issues

Open for the documentation brief, from report 03 section 2:

- the 3.1 versus 3.05 rounding in `docs/LLM_JUDGE_REPORT.md`;
- the two-versus-three Kaiser count;
- the remaining `results/deepika/` paths and the Databricks-side notebook
  name in `docs/LLM_JUDGE_REPORT.md` sections 6 to 8;
- the 7 empty trailing columns in `eval/judge/human_ratings_ds.csv`
  (moved unchanged);
- `docs/handoff/deepika.md` and her devlog entries, which only she can write.
