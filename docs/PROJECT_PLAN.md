# Team 7 Project Plan (revised 2026-11-22; paths updated 2026-11-25)

**Healthcare Market Intelligence & Strategic Signal Assistant**
Team: Lashana Narayan, Deepika Shrestha, Pranav · MS-AAI 530 · Final package due **Sun Dec 7, 11:59 pm**

This replaces the plan in the original proposal. Main changes: fewer documents and categories, a concrete fictional organization, Databricks-hosted open-weight models instead of Claude (Claude isn't available in the USD workspace), and a timeline compressed to fit Dec 7.

## 1. Problem, users, use case

- **Research question:** Can an LLM consistently turn healthcare documents into evidence-grounded strategic signals, and how much do organization context, structured output, and grounding rules reduce unsupported claims?
- **Organization:** *Cascadia Clinical Decisions* (fictional), a clinical decision support / utilization management software vendor whose fastest-growing segment is California Medi-Cal behavioral health. See `configs/cascadia/profile.md`. Fictional so we can discuss strategy freely; competitors are real, public companies.
- **Users:** Cascadia's product strategy and market intelligence analysts.
- **Use case (weekly brief):** Each week the analyst loads that week's documents. The assistant produces one JSON signal per document (summary, category, relevance, business impact, opportunity/risk, affected products, quoted evidence, what to monitor next), checks every quote against the source, and assembles a one-page brief of High and Medium signals. The analyst reviews the brief; nothing is treated as fact without the quoted evidence.

## 2. Categories and relevance

Three categories, assigned by **who acted**:

| Category | Who acted |
|---|---|
| Regulatory/policy | A government body or government-commissioned reviewer (CMS, DHCS, ONC, FDA, legislature, EQRO, MedPAC) |
| Payer/UM | A health plan, payer, or payer trade group |
| Market/technology | Anyone else: competitors, vendors, industry trends |

Relevance is High / Medium / Low, defined in `configs/cascadia/profile.md`.

## 3. Dataset: 15 documents

| Split | Regulatory | Payer/UM | Market/tech | Decoy (low relevance) | Total | Used for |
|---|---|---|---|---|---|---|
| Dev | 1 | 1 | 1 | 1 | 4 | Writing and revising prompts |
| Eval | 3 | 3 | 3 | 2 | 11 | Final scored comparison only; never used to tune prompts |

All documents are real and public. Metadata is in `data/manifest.csv`; extracted text is in `data/dev/` and `data/eval/`.

## 4. LLM integration

- **Platform:** USD Databricks Foundation Model APIs (pay-per-token serving endpoints), called through the OpenAI-compatible client in the Databricks SDK. No API key in code.
- **Main model:** `databricks-meta-llama-3-3-70b-instruct` (open-weight, 128K context).
- **Comparison model:** `databricks-meta-llama-3-1-8b-instruct`, running the final prompt. Same model family, so differences reflect size. This supports the course outcomes on cost, latency, and hosted vs. open-weight tradeoffs.
- **Reproducibility:** temperature 0; every call saved to `eval/runs/*.jsonl` with prompt version, endpoint, tokens, latency, raw output, parsed signal, and quote checks.

## 5. Prompt iteration (appendix, 20% of grade)

| Version | Adds | Written |
|---|---|---|
| v1 | Baseline: field list only, no organization context, JSON requested but not enforced | Done |
| v2 | Organization profile, field-by-field guidance, JSON schema enforced | Done |
| v3 | Grounding and safety rules (from proposal): facts only from the source, separate facts from interpretation, "Insufficient evidence" when needed, no invented competitors/requirements/statistics, quote each principal claim, frame recommendations as areas to investigate | **After** reviewing v2 dev-set results, so each rule traces to an observed problem |

Story for the appendix: v1 → test on dev → problems → v2 → test → problems → v3.

**Context/safety features (requirement 4):** organization-profile context, schema-enforced output, and a code-based quote verifier that marks every quote exact / near / not found.

## 6. Evaluation (11 eval documents)

**Human labels first.** Lashana (`eval/labels.csv`) and Deepika (`eval/labels_deepika.csv`) independently label category and relevance for the 11 eval docs *before* seeing model output. Disagreements are discussed, and the agreed labels go in **`eval/labels_final.csv`**, the answer key the scoring code uses (`signals.data.load_labels()`).

| Metric | How measured |
|---|---|
| Valid output | Automatic: JSON parses and matches schema |
| Correct category | Automatic vs. human label |
| Relevance agreement | Automatic vs. human label (exact match) |
| Quotes verified | Automatic: share of quotes found in the source |
| Unsupported claims | Human: any factual claim not in the source? Yes/No |
| Usefulness | Human: 1–5 |
| Consistency | v3 run twice; same category and relevance both times? |
| Cost and latency | Automatic: tokens and seconds per document |

**Runs:** v1, v2, v3 on the 70B model; v3 repeated once on 70B (consistency); v3 on the 8B model. About 55 calls in total.
Report results as counts (e.g., 9/11) with a per-document table; with 11 cases, small differences aren't meaningful and the small sample is a stated limitation.

## 7. Timeline and owners

| Dates | Milestone | Owner |
|---|---|---|
| Nov 22–26 | Organization profile, 15 sources, schema, pipeline, v1/v2, dev-set runs, Module 4 check-in | Lashana |
| Nov 26–28 | Independent eval labels (two labelers) | Two members (TBD) |
| Nov 29–Dec 2 | v3 prompt, evaluation notebook, full eval runs, results table | Deepika |
| Dec 2–3 | Weekly-brief output and demo run | Deepika |
| Dec 3–6 | README, documentation, appendix, AI-use & ethics reflection, GitHub cleanup | Pranav |
| Dec 5–6 | Record presentation (≤5 min intro + ≥5 min notebook demo) | All |
| Dec 7 | Submit | All |

## 8. Deliverables mapped to the rubric

| Rubric item (weight) | Where it comes from |
|---|---|
| GitHub repository (25%) | This repo: notebooks, the `signals/` package, prompts, schema, sources, results, README |
| Documentation (25%) | Sections above plus results, limitations, recommendations |
| Prompt & testing appendix (20%) | `prompts/v1–v3`, dev-set observations, eval table, selected outputs |
| AI use & ethics reflection (10%) | AI-use log kept during development; risks: hallucinated regulation, overreliance, copyright of sources, no PHI used |
| Presentation & demo (20%) | Notebook walk-through on one representative document and the weekly brief |

## 9. Repository layout

```
configs/cascadia/profile.md           Cascadia profile, categories, relevance scale
configs/cascadia/signal_schema.json   Output schema
prompts/v1.md, v2.md, v3.md           Prompt versions; CHANGELOG.md
signals/                              Python package: data loading, model client, schema check, quote verifier, pipeline
notebooks/01_run_signals.py           Databricks notebook: dev-set and eval runs
data/manifest.csv                     Document metadata and split
data/dev/, data/eval/                 Extracted document text (eval is sealed)
eval/                                 Labels, labeling guide, dev observations; runs/ holds one JSONL file per run
tests/                                Offline tests run by CI
docs/                                 Plan, documentation, roadmap, devlog, decisions, handoff notes
```
