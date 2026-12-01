# 2026-11-30 Lashana Narayan: Note on independent versus post-discussion labels

- Author: Lashana Narayan
- Roadmap stage: 2 (supporting note from the stage 1 owner)
- AI tools and models used: Claude Code (Claude Opus 5.5,
  `claude-opus-5-5`)
- Pull request or commit: branch `lashana/label-agreement-note` (to be
  filled in)

## What changed and why

Deepika Shrestha's evaluation report gives relevance agreement of 10/11
(kappa 0.86). Her independent label file in this repository agrees with
Lashana Narayan's on relevance for 7/11. The difference is that her
evaluation used labels revised after the two labelers discussed them
(MKT04, PAY03 and PAY04 changed from High to Medium). Lashana Narayan
confirmed that Deepika's later labels are post-discussion. A section in
`eval/labeling_guide.md` now records both sets of figures and says the
independent ones are the inter-labeler agreement to report. It also
records the open MKT03 difference between the two answer keys.

## Files touched

- `eval/labeling_guide.md`: new section "Independent versus
  post-discussion labels".
- This entry.

## How it was verified

Agreement and Cohen's kappa were computed with a short Python script over
`eval/labels.csv`, `eval/labels_deepika.csv` and a copy of Deepika's
current label file exported from her Databricks folder
(`Final_Project_Deepika/eval/labels_deepika.csv`). The three changed
documents were listed by the same script. `ruff check .` printed
`All checks passed!` and `python -m pytest` printed `18 passed`.

## AI contribution and human review

Claude Code found the discrepancy, computed the figures and drafted the
note. Lashana Narayan confirmed that the later labels are post-discussion.

To be completed by Lashana Narayan after review:

## Open issues

- Settle MKT03 relevance (High in `labels_final.csv`, Medium in Deepika's
  evaluation), then re-score the evaluation runs.
- Deepika's 55 evaluation runs are not yet in `eval/runs/`.
