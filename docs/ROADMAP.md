# Roadmap

This roadmap lists the development stages in relay order. Owners and
teammates' agents update the Status, Started and Finished fields and tick
exit criteria. Stage definitions and exit criteria change only by a
decision record, which is linked from the stage.

| Stage | Name | Owner | Status | Started | Finished |
| --- | --- | --- | --- | --- | --- |
| 0 | Repository setup | Pranav Dhinakar | in progress | 2026-11-12 | |
| 1 | Data, profile, pipeline, V1 and V2 | Lashana Narayan | done | 2026-11-22 | 2026-11-27 |
| 2 | V3, verifier, evaluation | Deepika Shrestha | in progress | 2026-11-27 | |
| 3 | Consolidation and end-to-end testing | Pranav Dhinakar | done | 2026-12-04 | 2026-12-05 |
| 4 | Presentation and submission | All | in progress | 2026-12-05 | |

## Stage 0, Repository setup

- Owner: Pranav Dhinakar
- Scope: repository skeleton and audit framework, before week 1 work.

Exit criteria:

- [ ] Skeleton matches `docs/setup/02-repo-spec.md`
- [x] CI passes on `main`
- [x] Teammates added as collaborators
- [x] First devlog entry and decision record merged

## Stage 1, Data, profile, pipeline, V1 and V2

- Owner: Lashana Narayan
- Scope (proposal weeks 1 and 2): organization profile, source collection,
  test-set labeling, API pipeline, V1 and V2 prompts, JSON schema.

Exit criteria:

- [x] Organization profile final
- [x] Sources collected and listed in `data/manifest.csv` with a dev/eval
      split
- [x] Labeling guide written and frozen (`eval/labeling_guide.md`, written
      after the first labels; see the guide)
- [x] Evaluation labels set by two labelers and frozen
      (`eval/labels_final.csv`, reconciled 2026-11-27)
- [x] JSON schema defined
- [x] API pipeline produces signals for the dev set with V1 and V2
- [x] Handoff note written (`docs/handoff/lashana.md`)

Decisions: [0002](decisions/0002-source-text-storage.md),
[0003](decisions/0003-cascadia-organization-profile.md),
[0004](decisions/0004-databricks-llama-models.md),
[0005](decisions/0005-categories-and-dataset.md).

## Stage 2, V3, verifier, evaluation

- Owner: Deepika Shrestha
- Scope (proposal weeks 3 and 4): V3 prompt, quote verifier, evaluation
  harness, full evaluation runs, results table, weekly-brief output.

Exit criteria:

- [x] V3 prompt (reviewed on the dev set and frozen before the
      evaluation)
- [x] Quote verifier with tests (`signals/verifier.py`,
      `tests/test_verifier.py`; Deepika Shrestha's strict verifier is in
      her notebook, without separate tests)
- [x] Evaluation harness (`notebooks/02_evaluation_deepika.ipynb`)
- [x] Full evaluation runs committed in `eval/runs/` (2026-11-30)
- [x] Results table generated from committed runs
      (`notebooks/02_score_and_brief.py`, `eval/results_eval.csv`)
- [x] Weekly-brief output (`docs/examples/weekly_brief_v3_70b.md`)
- [ ] Handoff note written (`docs/handoff/deepika.md` is still the empty
      template: date, next owner and every section are blank)

## Stage 3, Consolidation and end-to-end testing

- Owner: Pranav Dhinakar
- Scope (proposal week 5, extended per
  [decision 0001](decisions/0001-relay-structure.md)): consolidation into
  one application, end-to-end testing, documentation, appendix, reflection,
  GitHub.

Exit criteria:

- [x] One coherent application with a demo interface (`app/`,
      Streamlit, 2026-12-04)
- [x] End-to-end use-case tests (`tests/test_app_e2e.py`,
      `tests/test_app_tabs.py`, offline)
- [x] README complete (review path, screenshots, demo GIF and video link;
      `docs/screenshots/`, `README.md`)
- [x] Project documentation, prompt and testing appendix, and AI use and
      ethics reflection written in `docs/` (`docs/PROJECT_DOCUMENTATION.md`,
      `docs/APPENDIX.md`; the `confirm: Pranav` markers are gone, and the
      VERIFY items that name Deepika remain)
- [x] Hosted copy and Codespaces review paths (`app/requirements.txt`,
      `.devcontainer/devcontainer.json`; pull requests #5 and #6)

## Stage 4, Presentation and submission

- Owner: All
- Scope (proposal week 5): recorded presentation and submission.

Exit criteria:

- [ ] Recorded presentation with demo
- [ ] Repository shared with the instructor
- [ ] Peer evaluations submitted

Stage end dates are set by the team and recorded here when agreed.
