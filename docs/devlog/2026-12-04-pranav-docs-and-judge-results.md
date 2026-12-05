# 2026-12-04 Pranav Dhinakar: Documentation, appendix and judge report update

- Author: Pranav Dhinakar
- Roadmap stage: 3
- AI tools and models used: Claude Code with Claude Opus 5.5 (`claude-opus-5-5`)
- Pull request or commit: f0f3be4, 095f94e, d2408f2 on `pranav/stage3-app`
- Reviewed by: Pranav Dhinakar, 2026-12-05

## What changed and why

The documentation still reported the human review as not done and had no
coverage of hosted versus local deployment, optimization or cost.

`docs/PROJECT_DOCUMENTATION.md`:

- Section 8 adds the blind human ratings and the LLM-judge study (44
  signals), with human figures recomputed from
  `eval/judge/human_ratings_ds.csv` and judge figures cited to the saved
  outputs of `notebooks/03_llm_judge_deepika.ipynb`. It also adds a table
  of the three places where Deepika's figures differ from the repository's
  (quote checker, weekly brief, labeler agreement), leading with the
  repository's figures as decided on 2026-12-04, with the reason for each
  difference.
- The strict-checker row, the claim-grounding check and the 128K context
  figure now name their sources. The flagged REG03 name is the publisher
  recorded in `data/manifest.csv`, which closes that VERIFY.
- The evaluation date reads 2026-11-28 UTC (2026-11-27 Pacific time).
- Section 3 adds the CLI-profile credentials and the judge model; section
  5 adds the blind review and judge; section 6 describes the demo app.
- Section 9 replaces "human review not completed" with the one-rater and
  judge limitations; section 10 adds misuse and accessibility.
- New section 13: hosted Databricks versus local Ollama Q4_K_M on MKT01
  (`eval/smoke/`, `app/demo_cache/`), quantization as the optimization
  example, run token totals, and deployment options. Cost is in tokens
  only; no price list is used. Sources moved to section 14.
- Section 11 (AI use) is unchanged, as Pranav asked: AI use will be
  confirmed later. It still says an LLM judge was rejected (item 3) and
  that every model configuration rated MKT03 Medium (item 1, should be
  "every valid configuration"). Section 8 notes that the judge was built
  afterwards.
- Sentences that state an opinion are marked `<!-- confirm: Pranav -->`.

`docs/APPENDIX.md`: the human-review placeholder is replaced by the rating
design, the judge settings and a pointer to the judge prompt and rubric
(`JUDGE_SYSTEM`, `judge_user_message`, code cell 3 of the judge notebook);
section 4 adds the human and judge results; the prompt-comparison and
strict-checker statements name their sources; the open items are updated.

`docs/LLM_JUDGE_REPORT.md`: human mean usefulness 3.05 (was 3.1) and three
Kaiser Permanente items in open item 1 (was two), with a correction line
at the end.

## Files touched

`docs/PROJECT_DOCUMENTATION.md`, `docs/APPENDIX.md`,
`docs/LLM_JUDGE_REPORT.md`, this entry.

## How it was verified

The hub fact-check script was rerun against this branch: dev and eval
run figures, per-document relevance (0 mismatches of 55) and the gold
table (0 mismatches of 11) all match. The human figures (8/44 yes, 134
points, mean 3.05, distribution 8/2/16/16/2, 6 of 8 on decoys, Kaiser
notes R007, R034, R044, 21 and 29 changes from the 12-02 file) were
recomputed from the CSVs. Judge token totals (150,714 and 19,693) are the
sum of the 44 per-item lines in the judge notebook output. No model calls
were made. `ruff check .` passes; `python -m pytest` gives 42 passed.

## AI contribution and human review

Claude Code drafted every change from the audit reports and the committed
files. Pranav reviews the drafts, keeps or rewrites each sentence marked
for his confirmation, and writes the AI-use section himself.

## Open issues

- Section 11 (AI use), including items 1 and 3 above and the teammates'
  tool lines, waits for Pranav and his teammates.
- VERIFY (Deepika Shrestha): the final human ratings were completed before
  any judge output was seen.
- The judge's ratings file, the configuration key and the judge run log
  are only in Deepika's Databricks folder.
