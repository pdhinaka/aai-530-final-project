# AAI-530 Team 7 — LLM-as-Judge Evaluation: Summary Report

**Project:** Strategic-signal extraction for Cascadia Clinical Decisions (fictional healthcare software company)
**Author:** Deepika Shrestha — workstream: blind human ratings → LLM-as-judge evaluation
**Date:** 2026-12-03 (judge run logged 2026-12-04 02:06 UTC)
**Source notebook:** `notebooks/03_llm_judge_deepika.ipynb`
**Audience:** Sections 1–6 are written for a general, non-technical reader. The handoff note and devlog at the end are for the project team.

---

## 1. The short version (plain-language summary)

Our pipeline turns healthcare news documents into short intelligence summaries for a healthcare software company. To check their quality two independent ways, we had **a human expert and an AI "judge"** — a different AI model — rate the same 44 summaries **blind**: neither rater knew which version of the system produced which summary. Each answered two questions:

1. Does the summary claim something its source document does not actually support? (Yes/No)
2. How useful would this summary be to a company analyst reading a weekly market brief? (1 = not useful, 5 = highly useful)

**Headline findings:**

* On the supported/not-supported question, the AI judge agreed with the human on **36 of 44 summaries (82%)**.
* But the agreement is one-sided: the human expert caught **8 summaries containing unsupported claims**; the AI judge caught **zero**.
* The AI judge graded usefulness about **one point higher** than the human on average (4.1 vs 3.05), and gave a top score of 5 to nine summaries the human scored 3 or lower (an 11-item gap of two or more points overall).
* **Bottom line:** the AI judge is a fast, cheap, consistent first pass — but too lenient to replace a human reviewer. Use it as a second opinion that almost never disagrees, not as the final gatekeeper.

## 2. AI tools used

* **Judge model:** `system.ai.gpt-oss-120b` — an open-weight reasoning model (OpenAI's gpt-oss family) hosted by Databricks and called through the Databricks AI Gateway with the standard OpenAI-style chat interface. It was deliberately chosen from a **different model family** than the one that wrote the summaries (Meta Llama), so the judge is not grading its own work.
* **Summary-generating models (context):** Meta Llama 3.3 70B (main model) and Llama 3.1 8B (small-model comparison) produced the 44 summaries under two prompt versions (v2, v3) — 4 configurations × 11 documents: v2-70B, v3-70B, v3-70B repeated (stability check), v3-8B.
* **Platform:** Databricks serverless notebooks. Results are plain CSV files; every judge call is logged to an immutable JSONL record with latency and token counts (`results/runs/20261204T020620Z_judge_gpt-oss-120b_ffd2.jsonl`).
* **Blind design:** ratings ran without any knowledge of the configuration; the item-to-configuration key (`rating_key.csv`) was opened only after all judging was done.
* **Practical AI note:** gpt-oss is a *reasoning* model — it drafts private "thinking" before answering. The first run failed 20 of 44 times because a 400-token answer budget was consumed by thinking before the answer appeared. Raising the budget to 3,000 tokens fixed it: the final run succeeded on **44/44 items, first attempt, ~3.5 seconds each** (150,714 tokens read in, 19,693 written out, total judging time under three minutes).

## 3. What we did, step by step

1. The evaluation pipeline produced 44 summaries from 11 sealed healthcare news documents (4 configurations × 11 documents), shuffled into a blind rating sheet (`rating_sheet.csv`).
2. A human expert (Deepika, "DS") rated all 44 items blind and added a note on every rating (`eval/judge/human_ratings_ds.csv`).
3. The AI judge rated the same 44 items blind. For each item it saw only three things: the original source document, the summary, and the evidence quotes the summary cited. It returned its Yes/No and 1–5 ratings with a short written justification.
4. We compared the two ratings item by item, and only then revealed which configuration produced which summary, to average ratings per configuration.

## 4. Results

| Configuration | Unsupported claims (judge) | Unsupported claims (human) | Avg usefulness (judge) | Avg usefulness (human) |
| --- | --- | --- | --- | --- |
| v2 prompt, 70B model | 0/11 | 2/11 | 4.18 | 3.00 |
| v3 prompt, 70B model | 0/11 | 2/11 | 4.00 | 3.18 |
| v3 prompt, 70B model, repeat run | 0/11 | 2/11 | 4.00 | 3.18 |
| v3 prompt, 8B model | 0/11 | 2/11 | 4.27 | 2.82 |

Overall agreement between the AI judge and the human:

* **Supported/not-supported:** agree on 36/44 (82%). Every one of the 8 disagreements is the same direction — human says "unsupported claim present", judge says "none".
* **Usefulness:** the average gap is 1.07 points; the exact same score on only 9/44 (20%); within one point on 33/44 (75%).

How each rater used the 1–5 scale (44 items):

| Score | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| AI judge | 0 | 7 | 1 | 16 | 20 |
| Human | 8 | 2 | 16 | 16 | 2 |

The human used the whole scale, including 8 bottom scores. The judge never scored below 2 and gave a 5 to nearly half of all summaries.

## 5. Interpretation — what the numbers mean

**The judge's misses are instructive, not random.** The 8 unsupported claims the human caught are subtle and plausible-sounding:

* Three summaries describe **Kaiser Permanente as a "competitor"** of the software company. Kaiser is a health plan and care provider — a potential customer, not a rival vendor. A reader would not notice unless they know the market.
* Two summaries reworded a study's **"control group"** of 2,269 women as women "without breast cancer" — a small change that quietly misstates the science; a third altered the study's figures on PFAS chemical exposure.
* One overstated the scope of a California law (applying it to "public-sector behavioral health organizations" when the source says otherwise), and one said UnitedHealthcare was "exempting rural providers" from prior authorization when the source supports something narrower.

Six of the eight missed claims sit on the deliberately planted low-relevance "decoy" documents — the summaries that should have been downplayed were also the ones with quiet factual errors. These are exactly the errors a busy reader skims past, and exactly the ones the AI judge skimmed past too.

**The judge is generous, not corrupt.** Nothing suggests the judge is biased toward any configuration — its scores are uniform across all four (0 unsupported, 4.0–4.3 usefulness everywhere). The pattern is leniency: it rarely finds fault and rarely withholds a top score. This is a known behavior of LLM judges and is why they work better as triage than as final arbiters.

**Practical reading for the team:**

* When you need scale and speed, the AI judge delivers: 44 careful reads in under three minutes, with a written justification for every rating.
* Do **not** use it as the only reviewer for factual grounding — it never flags anything, so "passed the AI check" would be a misleading badge of safety.
* The judge's real value is consistency and triage: use it to surface low scores and to double-check that nothing changed between runs; keep final quality and factual-accuracy calls human.

## 6. Limitations (state these in any write-up)

* **Small sample.** 44 summaries from 11 documents; differences of one or two items are not meaningful. Per-configuration numbers are indicative only.
* **One judge, one human.** A single judge model and a single human rater. A second human rater would show how much of the usefulness gap is the judge versus the scale being subjective.
* **Subjective scale.** The 1.07-point usefulness gap may partly reflect a stricter use of the scale by the human, not pure judge error — but the zero-versus-eight miss count on unsupported claims is not explainable by scale taste.
* **Family effect.** The judge and the summary generator are both LLMs; even from different families, they may share blind spots about what counts as "supported."

---

## 7. Handoff note

**Official outputs of this evaluation (in `results/deepika/`):**

* `rating_sheet_llm.csv` — 44 judge ratings: item, doc, unsupported Yes/No, usefulness 1–5, written rationale, judge model, status (all 44 "ok").
* `rating_judge_summary.csv` — per-configuration aggregates (the table in Section 4).
* `results/runs/20261204T020620Z_judge_gpt-oss-120b_ffd2.jsonl` — immutable per-call log (latency, tokens, temperature, model). A partial duplicate `20261204T020058Z_judge_gpt-oss-120b_32ef.jsonl` (40 items) is from an interrupted first re-run — safe to ignore or delete.
* Human ratings: `eval/judge/human_ratings_ds.csv` (rater DS, 44/44, with per-item notes). This is the file the agreement cell reads — NOT `rating_sheet_done.csv`.
* Notebook: `LLM_as_Judge_Rating_Sheet` (Deepika's home folder). Cells: 1 explanation, 2 `%pip install -q "databricks-sdk[openai]"` (required on a fresh serverless session), 3 setup/widgets, 4 judge run, 5 per-config aggregate, 6 judge-vs-human agreement.

**Do not confuse with the parallel judge artifacts** also in `results/deepika/` from the `02_llm_judge` notebook flow: `llm_judge_ratings.csv`, `llm_judge_by_config.csv`, `llm_judge/judge_gpt-oss-120b.jsonl`. Those come from a separate judge run; the numbers quoted in this report are from `rating_sheet_llm.csv` + `rating_judge_summary.csv`.

**Locked — do not change:** `rating_sheet.csv` + `rating_key.csv` (blind pair), `eval/labels_final.csv` (gold), `eval/eval_seal.json`, `eval/frozen_config.json`, and the raw `results/runs/` JSONLs. Changing any of them invalidates the blind design or the frozen eval.

**How to re-run:**

* Full judge run (44 model calls): open `LLM_as_Judge_Rating_Sheet`, run cells 2–4 in order. Widgets: `project_dir` (defaults to the clone) and `judge_endpoint` (default `system.ai.gpt-oss-120b`; switching the model starts a fresh judge run — 3 other system.ai models are in the dropdown).
* Re-running only the agreement (cell 6) or the aggregate (cell 5) costs **no model calls** — they read the saved CSVs. Edit the human ratings file, re-run cell 6, done.
* Judge model calls go through the **AI Gateway route** (`/ai-gateway/mlflow/v1`), not the serving-endpoints route used by the Llama generation runs — `system.ai.*` models are not served under `/serving-endpoints` in this workspace.

**Open items:**

1. Fold the 8 human-caught unsupported claims into the v4 rubric work (6 of 8 are on the decoy docs DEC02/DEC03; three are "competitor" mislabels of Kaiser Permanente, two are "control group" rewordings).
2. Consider a second judge model (dropdown already supports it) to test whether the zero-miss leniency is model-specific.
3. If a second human rater rates the sheet, add their column and compare judge vs both humans.
4. Always state the small-sample limitation (44 items, 11 documents).

---

## 8. Devlog

* **2026-12-03 (logged 2026-12-04 UTC)** — Built and ran the LLM-as-judge evaluation on the 44-item blind rating sheet. Notebook `LLM_as_Judge_Rating_Sheet`: judge = `system.ai.gpt-oss-120b` at temperature 0, strict-JSON rubric (unsupported_claim_yes_no, usefulness_1to5, rationale), blind to configuration; `rating_key.csv` opened only after judging. Discovered `system.ai.*` models are **not** reachable via `signal_lib.get_client()` (the `/serving-endpoints` route returns 404 for them) — routed judge calls through the AI Gateway OpenAI-compatible endpoint (`/ai-gateway/mlflow/v1`, auth via `WorkspaceClient().config.authenticate()`). First run: 24/44 ok — gpt-oss reasoning consumed the 400-token `max_tokens` budget before emitting JSON; raised to 3,000 → final run **44/44 ok, all first-attempt, mean 3.52s, 150,714 in / 19,693 out tokens** (log `20261204T020620Z_judge_gpt-oss-120b_ffd2.jsonl`). Human ratings supplied by DS in `rating_sheet_rated_final_12032026.csv` (44/44, with notes). Agreement: unsupported-claim Yes/No 36/44 (82%) — all 8 disagreements one-directional (human yes, judge no; 6 of 8 on decoy docs); judge flagged 0 unsupported claims overall vs 8 by the human. Usefulness: MAD 1.07, exact 9/44 (20%), within-1 33/44 (75%); judge means 4.18/4.00/4.00/4.27 vs human 3.00/3.18/3.18/2.82 (v2-70B/v3-70B/v3-70B-repeat/v3-8B) — consistent judge leniency, not config bias. Outputs: `rating_sheet_llm.csv`, `rating_judge_summary.csv`. Note: a parallel judge flow in notebook `02_llm_judge` produced separate artifacts (`llm_judge_ratings.csv`, `llm_judge_by_config.csv`, `llm_judge/`) — kept distinct from this run's outputs.

---

Correction (2026-12-04, Pranav Dhinakar): the human mean usefulness in section 1 now reads 3.05 (134 points over 44 items in `eval/judge/human_ratings_ds.csv`; it was rounded to 3.1), and open item 1 now counts three Kaiser Permanente "competitor" items (R007, R034, R044), matching section 5. Nothing else in this report was changed.
