# Healthcare Market Intelligence & Strategic Signal Assistant

**Team 7:** Lashana Narayan, Deepika Shrestha, Pranav Dhinakar
**Course:** MS-AAI 530 Large Language Models, University of San Diego. Final Project 7.1.
**Status:** For team review. Design, data, prompt iteration, the evaluation runs, the blind human ratings, the LLM-judge study and the demo app are complete. Statements still awaiting confirmation are marked and name the teammate who must confirm them. The prompts, test cases, criteria and selected outputs are collected in `docs/APPENDIX.md`.

---

## 1. Purpose and intended users

Healthcare software companies face a constant stream of regulatory, payer, and competitor developments. Analysts spend hours deciding which ones matter. This project builds an LLM workflow that reads healthcare documents and turns each into a structured **strategic signal**: what happened, who acted, how relevant it is to the company, the likely business impact, supporting quotes from the source, and what to monitor next. The signals are assembled into a weekly brief.

**Research question.** Can an LLM consistently turn healthcare documents into evidence-grounded strategic signals? How much do organization context, structured output, and grounding rules reduce unsupported claims?

**Organization.** The signals are written for *Cascadia Clinical Decisions*, a fictional clinical decision support (CDS) and utilization management (UM) software company. Its core customers are national health plans, and its fastest-growing segment is California Medi-Cal behavioral health (county Mental Health Plans and DMC-ODS counties). It sells four products:
- **Cascadia Criteria:** medical-necessity criteria.
- **Cascadia Auth:** prior-authorization workflow, including FHIR electronic prior authorization.
- **Cascadia BH:** behavioral health level-of-care and documentation support.
- **Cascadia Insights:** quality-measure analytics.

The full profile is in `configs/cascadia/profile.md`. The company is fictional so strategy can be discussed freely; the competitors named (InterQual, MCG, eviCore, Carelon, Cohere Health, Availity, Netsmart, Qualifacts) are real, public companies.

**Intended users.** Product strategy and market intelligence analysts at Cascadia.

**User experience.** Each week the analyst loads that week's documents. The assistant returns one JSON signal per document, flags any quote it cannot find in the source, and produces a ranked brief of High and Medium signals. The analyst reviews the brief and treats each signal as a lead to verify, not as an established fact.

## 2. Use case and signal definition

Each signal has nine fields (schema: `configs/cascadia/signal_schema.json`):

| Field | Content |
|---|---|
| `summary` | 2–3 sentences: what happened, who acted, when |
| `category` | `Regulatory/policy`, `Payer/UM`, or `Market/technology` |
| `relevance` | `High`, `Medium`, or `Low` for Cascadia |
| `relevance_rationale` | The product, customer obligation, or competitor that drives the rating |
| `business_impact` | Interpretation of what the development could mean for Cascadia |
| `opportunity_or_risk` | `Opportunity`, `Risk`, `Both`, or `Neither` |
| `affected_products` | Cascadia products affected, or `None` |
| `evidence` | Claims, each paired with a verbatim quote from the source |
| `monitor_next` | 1–3 things to monitor or investigate |

**Categories** are assigned by *who acted*:
- **Regulatory/policy:** a government body or government-commissioned reviewer acted.
- **Payer/UM:** a health plan, payer, or payer trade group acted.
- **Market/technology:** anyone else.

The rule keeps categories distinct; for example, a government rule about AI is Regulatory/policy, not Market/technology.

**Relevance:**
- **High:** directly affects a Cascadia product, a core customer obligation, or a named competitor, and likely requires action within 12 months.
- **Medium:** affects Cascadia indirectly, or is early-stage (a proposed rule, a pilot, or an announcement without details).
- **Low:** interesting healthcare news with no clear link to Cascadia.

## 3. LLM integration

| Item | Choice |
|---|---|
| Platform | USD Databricks Foundation Model APIs (pay-per-token serving endpoints), called through the OpenAI-compatible client in the Databricks SDK |
| Main model | `databricks-meta-llama-3-3-70b-instruct` (Meta Llama 3.3 70B Instruct, open-weight; 128K-token context as stated in Meta's model card, `huggingface.co/meta-llama/Llama-3.3-70B-Instruct`, a vendor figure we did not test) |
| Comparison model | `databricks-meta-llama-3-1-8b-instruct` (Llama 3.1 8B), running the final prompt |
| Settings | Temperature 0; maximum 2,500 output tokens; JSON schema enforced through `response_format` for prompts v2 and v3 |
| Credentials | None in code. The notebooks authenticate as the signed-in Databricks user. Outside Databricks, the code and the demo app use a Databricks CLI profile named in `DATABRICKS_CONFIG_PROFILE`, because personal access tokens are disabled in the USD workspace (`README.md`, `app/README.md`). |
| Judge model (evaluation only) | `system.ai.gpt-oss-120b` through the Databricks AI Gateway, temperature 0, maximum 3,000 output tokens (`notebooks/03_llm_judge_deepika.ipynb`, code cell 3) |

**Why this model.** The proposal originally named Claude Sonnet, but Claude isn't offered in the USD workspace. Llama 3.3 70B was chosen for four reasons:
- Its context window fits the longest source (~48K characters) without truncation.
- It follows JSON schemas reliably.
- It runs in the course workspace, so there are no separate keys or bills.
- As an open-weight model on a hosted platform, it fits the course's focus on hosted versus open-weight deployment.

The 8B model from the same family isolates the effect of model size on quality, latency, and cost.

## 4. Prompt and instruction strategy

Three prompt versions share the same schema and code, so differences in output come from the instructions (`prompts/`):

| Version | Instructions | Schema enforced |
|---|---|---|
| **v1** baseline | One line of role ("healthcare market intelligence analyst") plus a list of field names | No (JSON requested in text) |
| **v2** context | Cascadia role and readers, full organization profile (products, customers, competitors, categories, relevance scale), field-by-field guidance | Yes |
| **v3** grounding | v2 plus five grounding rules and stricter field guidance, each written in response to a problem observed with v2 (Section 8) | Yes |

**v3 grounding rules:**
1. Base every factual statement only on the document.
2. Don't invent competitors, requirements, deadlines, statistics, customer behavior, or financial impacts.
3. Copy quotes exactly, as one contiguous passage.
4. Each quote must directly support its claim; otherwise, remove the claim.
5. Keep facts separate from interpretation.

v3 also requires `business_impact` to start with "Interpretation:", weigh both opportunity and risk, use hypothesis language, and say "Insufficient evidence" when the document can't support a judgment. `monitor_next` items must name a dated milestone, an organization's next step, or a specific open question.

## 5. Context, evaluation, and safety features

1. **Organization context.** The Cascadia profile is inserted into the system prompt, giving the model the definitions it needs to judge relevance.
2. **Structured output.** A JSON schema is enforced by the serving endpoint (v2 and v3) and checked again in code (`signals.schema.validate_signal`). Invalid outputs are recorded as failures, not silently fixed.
3. **Code-based quote verification** (`signals.verifier.verify_quote`). Every quote is normalized (case, whitespace, curly quotes, dashes) and checked against the source text:
   - **exact:** the quote appears verbatim.
   - **near:** at least 90% of the quote matches one contiguous passage.
   - **not_found:** anything else, flagged for human review.
4. **Human review by design.** The brief presents signals as leads with their evidence. Business impact is labeled as interpretation, and unverified quotes are flagged.
5. **Reproducibility logging.** Every call is saved to `eval/runs/<run_id>.jsonl` with the prompt version, endpoint, temperature, token counts, latency, raw output, parsed signal, and quote checks.
6. **Blind human review and an LLM judge.** A human rater and a judge model from a different family (gpt-oss-120b) rated the same 44 evaluation signals for unsupported claims and usefulness, without knowing which configuration produced each one. The comparison measures how far an automated judge can stand in for the human check (Section 8).

## 6. Workflow and system design

```
data/<split>/<doc>.txt ──────┐
configs/cascadia/profile.md ─┼─► build prompt (v1 / v2 / v3)
prompts/<version>.md ────────┘            │
                                     ▼
              Databricks serving endpoint (Llama 3.3 70B or 3.1 8B)
                                     │  JSON (schema-enforced in v2/v3)
                                     ▼
                     parse + validate against schema
                                     │
                                     ▼
                  verify each quote against the source
                                     │
                                     ▼
            eval/runs/*.jsonl ─────► scoring vs. eval/labels_final.csv
                                     │
                                     ▼
                         weekly brief (High/Medium signals)
```

| Component | File |
|---|---|
| Pipeline library (loading, prompting, model calls, validation, quote checks, logging) | the `signals/` package |
| Run notebook (choose prompt versions, split, endpoint; Run All) | `notebooks/01_run_signals.py` |
| Evaluation notebook: labeling, agreement, sealing, frozen configuration, the 55 evaluation calls, strict quote check, claim-grounding check, error taxonomy (Deepika Shrestha) | `notebooks/02_evaluation_deepika.ipynb` |
| Scoring and weekly brief from the committed runs, against `eval/labels_final.csv` | `notebooks/02_score_and_brief.py` (`signals/scoring.py`, `signals/brief.py`) |
| Blind human ratings (rater DS) and the LLM judge (Deepika Shrestha) | `eval/judge/human_ratings_ds.csv`, `notebooks/03_llm_judge_deepika.ipynb`, `docs/LLM_JUDGE_REPORT.md` |
| Demo app (Streamlit) | `app/streamlit_app.py` (pages), `app/backends.py` (calls, cache, replay), `app/demo_cache/`, `app/README.md` |
| Example outputs | `docs/examples/` |

**Demo app.** The Streamlit app in `app/` puts the same pipeline in front of
an analyst. It imports the `signals/` package and calls its steps directly
(prompt building, model call, parsing, schema check, quote verification,
brief), so the app and the evaluation share one code path. It has three
tabs:

- **Analyze** takes a dev document or a pasted document with a title, a
  prompt version and a model, and shows the source text, the signal, the
  schema check, each quote's verifier status, tokens, latency, and where
  the result came from (live call, call cache or recorded run).
- **Compare** shows the raw V1 output next to the V3 signal for one dev
  document, the evaluation results table (`eval/results_eval.csv`), and
  Llama 3.3 70B, Llama 3.1 8B and a local quantized Qwen 3.5 9B on dev
  document MKT01 (`eval/smoke/`, `app/demo_cache/`).
- **Brief** builds the weekly brief with `signals.brief.build_brief` from a
  committed run or from the call cache, including the "Needs analyst
  review" section for signals with an unverified quote.

Every live call is cached in `app/demo_cache/` under a key that covers the
backend, model, prompt version, temperature, maximum tokens and hashes of
the schema and messages, so a repeated request makes no call. Calls have a
120-second timeout and no retries (`app/backends.py`). Without Databricks
credentials the app runs offline, says so on screen, and serves the cache
or the matching committed run, labeled "recorded run". The app refuses
evaluation document IDs, so the sealed set cannot be sent from it, and it
never writes to `eval/runs/`. Offline end-to-end tests are in
`tests/test_app_e2e.py`.

## 7. Test cases and evaluation design

**Dataset.** There are 15 real, public documents (Section 14): 4 for development (prompt iteration) and 11 for evaluation, which are never used to tune prompts. Each split covers all three categories plus deliberately low-relevance **decoy** documents. The decoys test whether the system can tell interesting healthcare news from news that matters to Cascadia.

| Split | Regulatory | Payer/UM | Market/tech | Decoy | Total |
|---|---|---|---|---|---|
| Dev | 1 | 1 | 1 | 1 | 4 |
| Eval | 3 | 3 | 3 | 2 | 11 |

The eval set also includes intentionally difficult cases:
- **REG04:** a *proposed* rather than final rule.
- **PAY04:** prior-authorization news mixed with a payment story.
- **MKT03:** a behavioral health software competitor's California win that isn't about UM.
- **MKT04:** a platform launch where prior authorization is one feature among many.
- **DEC02:** a government body's research press release.
- **DEC03:** a health plan acting as a care provider.

**Ground truth.** Category and relevance labels for the 11 eval documents are recorded before any eval-set output is viewed:
- Lashana's labels: `eval/labels.csv`.
- Deepika's labels, done independently: `eval/labels_deepika.csv`.
- The agreed answer key: `eval/labels_final.csv`.

**Metrics:**

| Metric | Method |
|---|---|
| Valid output | Automatic: parses and matches the schema |
| Category accuracy | Automatic, against `labels_final.csv` |
| Relevance agreement | Automatic, exact match against `labels_final.csv` |
| Quote verification rate | Automatic: share of quotes rated exact or near |
| Unsupported claims | Human, blind to configuration: does the signal state any fact not in the source? (Yes/No). The LLM judge answers the same question |
| Usefulness | Human, blind to configuration: 1–5 rating for an analyst. The LLM judge gives the same rating |
| Consistency | v3 run twice; same category and relevance both times? |
| Cost and latency | Automatic: tokens and seconds per document |

**Runs:**
- v1, v2, and v3 on the 70B model.
- v3 repeated on the 70B model, for consistency.
- v3 on the 8B model.
- Human and LLM-judge ratings of 44 signals: v2 70B, v3 70B, the v3 70B repeat and v3 8B on the 11 evaluation documents. v1 is not rated because none of its outputs is valid.

That's 55 generation calls, plus 44 judge calls. With 11 cases, results are reported as counts with a per-document table, and small differences are not treated as meaningful.

## 8. Results of testing and revisions

### Development set (complete)

All runs used Llama 3.3 70B at temperature 0. The full log is in `eval/dev_observations.md`.

| | v1 | v2 | v3 |
|---|---|---|---|
| Valid output (schema) | 0/4 | 4/4 | 4/4 |
| Decoy rated Low | No (High) | Yes | Yes |
| Quotes verified (exact or near) | 7/8 | 7/8 | 5/6 |
| Interpretation labeled and hedged | No | No | Yes |
| Mean input / output tokens | 1,361 / 363 | 3,182 / 422 | 3,482 / 424 |
| Mean latency | 5.3 s | 6.3 s | 6.1 s |

**From v1 to v2.**
- v1 had no organization context, so it couldn't judge relevance: it rated a rare-disease drug approval High.
- Every v1 output failed validation, because `affected_products` listed generic items instead of Cascadia products.
- Adding the profile and enforcing the schema fixed both problems.

**From v2 to v3.** Reading the v2 outputs revealed four problems, and each became a v3 rule:
- An edited quote: the model rewrote a sentence's opening and presented it as verbatim.
- A quote that didn't support its claim.
- Confident, one-sided reasoning: fewer prior authorizations at payers was read as more demand for a prior-authorization product.
- Vague "monitor next" items.

**What v3 changed.** v3 labeled and hedged its interpretations and weighed risk against opportunity. The Cohere competitor launch moved from a pure opportunity to a competitive risk with a suggested response. It also no longer invented impacts for the decoy. But:
- The same edited quote reappeared despite an explicit "copy exactly" rule.
- One one-sided interpretation remained.
- v3 cited fewer quotes.

**Conclusion.** Prompt rules reduce grounding problems but don't eliminate them, so the code-based quote verifier is necessary, not optional.

### Evaluation set (11 documents)

Deepika Shrestha ran the evaluation on 2026-11-28 UTC (2026-11-27,
Pacific time; the run IDs carry UTC timestamps) after sealing the
evaluation documents and freezing the prompts, schema, endpoints and
temperature. All 55 records are in `eval/runs/` (run IDs in
`eval/eval_run_ids.json`). The table below is generated by
`notebooks/02_score_and_brief.py` against `eval/labels_final.csv`
(`eval/results_eval.csv`).

| | v1 70B | v2 70B | v3 70B | v3 70B repeat | v3 8B |
|---|---|---|---|---|---|
| Valid output | 0/11 | 11/11 | 11/11 | 11/11 | 11/11 |
| Category correct | 0/11 | 11/11 | 11/11 | 11/11 | 11/11 |
| Relevance exact | 0/11 | 7/11 | 7/11 | 8/11 | 5/11 |
| Quotes verified (repository checker) | 21/24 | 21/22 | 18/21 | 17/20 | 19/21 |
| Quotes verified (Deepika's strict checker) | 21/24 | 22/22 | 21/21 | 20/20 | 21/21 |
| Mean input / output tokens | 2,876 / 383 | 4,697 / 420 | 4,997 / 437 | 4,997 / 443 | 4,977 / 402 |
| Mean latency (s) | 11.1 | 14.7 | 22.0 | 7.0 | 3.7 |

Every row except the strict checker comes from `eval/results_eval.csv`.
The strict-checker row is the saved output of
`notebooks/02_evaluation_deepika.ipynb` (code cell 13, "RESULTS"); the
checker itself is in code cell 9 and is not part of the `signals/`
package.

**Two sets of figures.** Deepika's evaluation reports and the repository
differ in three places. This document leads with the repository's
figures and gives hers alongside, for these reasons:

| Figure | Repository (used here) | Deepika's report | Why they differ |
|---|---|---|---|
| Quotes verified, v2 / v3 / repeat / 8B | 21/22, 18/21, 17/20, 19/21 | 22/22, 21/21, 20/20, 21/21 | Her strict checker ignores punctuation and line breaks and accepts ellipses; `signals/verifier.py` does not. The repository checker is the one that decides which signals the weekly brief holds for review. v1 is 21/24 under both. |
| Weekly brief from v3 70B | 9 signals: 7 ready, 2 held (MKT04, REG02) | 9 signals, 0 held | Same cause: the brief holds a signal when the repository checker rejects one of its quotes (`docs/examples/weekly_brief_v3_70b.md`). |
| Relevance agreement between labelers | 7/11, Cohen's kappa 0.45 | 10/11, kappa 0.86 | 7/11 compares the two labelers' independent labels (`eval/labels.csv`, `eval/labels_deepika.csv`); 10/11 uses her label copy after the reconciliation discussion (`eval/labeling_guide.md`). The independent figure measures label reliability. |

- **Consistency:** the two v3 70B runs gave the same category and relevance
  on 10/11 documents; MKT04 changed from High to Medium.
- **Scoring note:** Deepika's summary report scored relevance with MKT03 as
  Medium. The agreed answer key has MKT03 as High, so each relevance count
  here is one lower than in her report.
- **Per-document results** and the three quote failures are in
  `docs/APPENDIX.md`, section 4.

**Interpretation** (from Deepika Shrestha's evaluation report, updated for
the agreed answer key):

1. **The prompt and schema work.** v1 failed the schema on all 11
   documents, so its 0/11 means no usable output, not wrong answers. v2 and
   v3 fixed this completely.
2. **Category is solved at this scale.** Every valid configuration
   classified 11/11, including the 8B model.
3. **Relevance is the hard part.** The 70B model matched 7 or 8 of 11; the
   8B model 5 of 11. Most misses over-rate: REG04 (a proposed rule) and
   PAY03 (a progress update) were rated High by every valid configuration
   despite v3's "at most Medium" rule, and MKT04 by three of four. The one
   under-rating is MKT03, a named competitor's California behavioral health
   win, rated Medium by every valid configuration.
4. **Model size matters for judgment.** The 8B model was the only
   configuration to over-rate a decoy (DEC02 rated Medium), and it also
   rated PAY04 High.
5. **Quotes are rarely invented once prompts are fixed.** Under Deepika's
   strict checker, all 3 rejected quotes came from v1. The repository's
   checker additionally rejects 3 v3 70B quotes; each is a faithful passage
   with different formatting (a PDF line break, a joined bullet list) or
   shortened with an ellipsis, which v3 forbids.
6. **Claim grounding.** Deepika's check of numbers, months and names in the
   free-text fields (`notebooks/02_evaluation_deepika.ipynb`, code cell
   16) found no invented numbers or months. It flagged one name in the
   REG03 summary of three configurations: "California State Legislature".
   That is the publisher of REG03 as recorded in `data/manifest.csv`, so
   the name is grounded in the source's metadata, although the heuristic
   did not find it in the extracted text.
7. **v2 versus v3 is a tie on relevance** (7/11 each), and MKT04 flipped
   between identical v3 runs. A one-document difference is noise. v3's
   measurable change is in how interpretation is written (development set,
   above).
8. **Weekly brief** (`docs/examples/weekly_brief_v3_70b.md`). The v3 70B
   run produced 9 High or Medium signals: 7 ready and 2 (MKT04, REG02) held
   for analyst review because a quote was not verified. Three are shown as
   High where the answer key says Medium (REG04, PAY03, MKT04), and MKT03
   is shown as Medium where the key says High. Analysts should treat the
   model's relevance as a starting point, not a ranking.

**70B versus 8B.** The 8B model matched 70B on validity, category and
quotes, and was faster in this run (3.7 s versus 7.0 to 22.0 s), but was
weaker on relevance (5/11 versus 7 to 8/11). Token use was nearly identical,
so the per-token price difference is the main cost difference (Section 13).
Latency varied with
endpoint load (22.0 s and 7.0 s for the same configuration) and should not
be used to rank models.

**Recommendation** (from Deepika Shrestha's report). Use the v3 70B
pipeline with the quote-verification gate for the weekly brief, keep an
analyst check on relevance (especially High items), and do not use the 8B
model for relevance judgments. Tighten the relevance definitions (for
example, proposed rules and indirect payer changes are Medium) in a new
prompt version written on the dev set, and re-test.

### Human ratings and the LLM judge (44 signals)

Deepika Shrestha built a blind rating sheet of 44 signals: four
configurations (v2 70B, v3 70B, v3 70B repeat, v3 8B) on the 11 evaluation
documents, shuffled, with no configuration column. One human rater (DS)
rated every item, and an LLM judge, `system.ai.gpt-oss-120b`, rated the same
items. The judge saw the source document, the signal and its quotes, and
returned a Yes/No for unsupported claims and a 1 to 5 usefulness score
with a rationale. The configuration key was opened only after both sets of
ratings existed. The judge prompt and rubric are `JUDGE_SYSTEM` and
`judge_user_message` in `notebooks/03_llm_judge_deepika.ipynb`, code cell
3. Her full report is `docs/LLM_JUDGE_REPORT.md`. An LLM judge was first
left out of the evaluation scope (Section 11, item 3); Deepika built it
afterwards, on 2026-12-03, as an addition to the human review.

Sources: the human figures are recomputed from
`eval/judge/human_ratings_ds.csv`. The judge figures and the
per-configuration split are the saved outputs of
`notebooks/03_llm_judge_deepika.ipynb` (code cells 3 to 5). The judge's
own ratings file, the configuration key and the judge run log are in
Deepika's Databricks folder, not in this repository, so those figures
cannot be recomputed from the repository.

| | v2 70B | v3 70B | v3 70B repeat | v3 8B | All 44 |
|---|---|---|---|---|---|
| Unsupported claim, human | 2/11 | 2/11 | 2/11 | 2/11 | 8/44 |
| Unsupported claim, judge | 0/11 | 0/11 | 0/11 | 0/11 | 0/44 |
| Mean usefulness, human | 3.00 | 3.18 | 3.18 | 2.82 | 3.05 |
| Mean usefulness, judge | 4.18 | 4.00 | 4.00 | 4.27 | 4.11 |

| Usefulness score | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Human | 8 | 2 | 16 | 16 | 2 |
| Judge | 0 | 7 | 1 | 16 | 20 |

The judge's per-score counts come from `docs/LLM_JUDGE_REPORT.md`; they
are consistent with its per-configuration means (181 points in total,
181/44 = 4.11).

Agreement between judge and human (`notebooks/03_llm_judge_deepika.ipynb`,
code cell 5): unsupported claims 36/44 (82%), and all 8 disagreements are
items the human marked as unsupported and the judge passed. Usefulness:
mean absolute difference 1.07, the same score on 9/44, within one point on
33/44. The judge run completed 44/44 items on the first attempt, with a
mean latency of 3.5 s, 150,714 input and 19,693 output tokens (the sum of
the per-item lines printed in code cell 3).

What the human found and the judge missed (from the rater's notes in
`eval/judge/human_ratings_ds.csv`):

- 6 of the 8 unsupported claims are on the two decoy documents (DEC02 x3,
  DEC03 x3); the other two are on REG03 and PAY04.
- 3 items (R007, R034, R044) describe Kaiser Permanente as a competitor of
  Cascadia. The organization profile does not list it as one.
- The rest are small changes to the source's facts, such as a study's
  comparison group or the scope of a law or a payer policy, that read as
  plausible.

What it means for this project:

1. **Usefulness and unsupported claims now have results.** The human rated
   2 of 11 signals in every configuration as containing an unsupported
   claim, and mean usefulness was about 3 on a 5-point scale. The decoy
   signals carry most of the unsupported claims: when the model writes an
   impact for a document that has none for Cascadia, it fills the gap.
2. **No configuration stands out.** Human usefulness ranges from 2.82 (8B)
   to 3.18 (v3 70B), a spread of 0.36, or 4 rating points summed over 11
   items, so the ratings do not separate v2 from v3 or 70B from 8B.
3. **The judge is lenient.** It flagged no unsupported claim in 44 items
   and scored usefulness about one point higher than the human on every
   configuration. Its zero is a different kind of miss than a scale
   difference: the human's 8 flags are factual errors, and the judge
   passed all of them. A passed judge check should not be shown to an
   analyst as a sign that a signal is grounded.
4. **Possible causes.** The judge prompt describes Cascadia as a
   behavioral-health EHR and analytics vendor and does not include the
   organization profile, so the judge could not know that Kaiser
   Permanente is not a competitor. The judge and the generator are both
   LLMs and may share blind spots about what counts as supported. With one
   judge model and one human rater, neither cause can be separated from
   rater taste.

Record of the ratings. The human ratings were revised between a first
file of 2026-12-02 (`docs/archive/deepika/rating_sheet_rated_DS12022016.csv`)
and the final file of 2026-12-03: 21 unsupported-claim answers and 29
usefulness scores changed, and the final file is the one used above. The
judge run is logged at 2026-12-04 02:06 UTC (2026-12-03 18:06 Pacific
time). VERIFY (Deepika Shrestha): the final human ratings were completed
before any judge output was seen.

## 9. Known limitations and failure modes

- **Small sample.** With 11 eval documents, each case moves a percentage by about 9 points. Results show tendencies, not statistically reliable differences.
- **Label reliability.**
  - The labels come from two team members, one of whom selected the documents.
  - Document IDs reveal each document's intended category, so labeling isn't fully blind.
  - Category and relevance are judgment calls, especially for the deliberately ambiguous cases.
- **Quote fidelity.** The model can alter quotes even when told not to. The verifier catches edits that change the text, but it can't judge whether a verbatim quote actually supports its claim. That still requires human review.
- **Interpretation quality.** Business-impact reasoning can be plausible but one-sided. Hedged language makes the uncertainty visible without removing it.
- **Category scheme edge cases.** The "who acted" rule is ambiguous when an organization plays two roles, such as Kaiser Permanente acting as a care provider rather than a payer.
- **Timeliness.** The system judges relevance from the document's content, not its date. An older notice (REG02, from 2023) can still be rated High even though it isn't news.
- **Source access.** Some state agency sites block automated download; one document came from the Internet Archive.
- **Relevance over-rating.** The most common error is rating a Medium
  document High when it mentions prior authorization or a named competitor
  (section 8), so the brief's High list overstates urgency.
- **One human rater, one judge.** Unsupported claims and usefulness rest
  on one human rater and one judge model over 44 items. A second human
  rater would show how much of the usefulness gap is the judge and how
  much is the scale.
- **The LLM judge is not a grounding check.** It passed all 8 signals the
  human flagged (Section 8), so its ratings cannot replace the human
  review or the quote verifier.
- **Not deterministic.** Temperature 0 did not guarantee identical output:
  one of 11 documents changed relevance between identical runs.
- **Cost not measured in dollars.** Tokens are logged, but token prices were
  not set, so cost is compared by tokens only (Section 13).
- **Two quote checkers.** The repository checker rejects faithful passages
  whose formatting differs from the source; the strict checker accepts
  them. Neither checks that a quote supports its claim.
- **Scope.** The system reads one document at a time and doesn't connect related developments, such as several prior-authorization announcements in the same month.

## 10. Ethical and responsible-use considerations

- **Hallucinated regulation or statistics.** A false deadline or requirement could drive wrong product or compliance decisions. This is mitigated by grounding rules, quote verification, and labeling interpretation as such. Residual risk remains, so human review is required.
- **Overreliance.** A polished brief invites trust. Signals are framed as leads to investigate, with evidence attached, and the documentation states the measured error rates.
- **Privacy.** Only public documents are used. No PHI or member data is processed, and none should be added to the pipeline.
- **Bias and framing.** Relevance reflects one fictional company's priorities. The model may also favor press-release framing, since companies describe their own announcements positively.
- **Intellectual property.** Sources are public press releases, fact sheets, notices, and legislation, used for non-commercial academic analysis. The repository keeps extracted text for reproducibility and links to the originals.
- **Transparency.** The model, prompts, and all outputs are logged and published in the repository.
- **Competitive intelligence ethics.** The system uses only public information about competitors.
- **Misuse.** Three misuses matter for this tool. First, treating a signal
  as a compliance finding: a summary of a rule is not legal advice, and a
  High rating is a model's guess (each valid configuration rated 2 to 5 of
  the 11 evaluation documents higher than the answer key, per the
  per-document table in `docs/APPENDIX.md` section 4). Second, pasting non-public material into the demo app's
  "Paste text" box: that text is sent to a hosted model endpoint, so
  member data, PHI or a competitor's confidential material must never be
  pasted. Third, using the brief to present an AI-written interpretation
  as a fact to customers or executives. The pipeline counters the first
  and third by labeling interpretation, attaching quotes and holding
  signals with unverified quotes, but it cannot stop a reader from
  forwarding a brief without checking it.
- **Accessibility.** The weekly brief is plain Markdown text, which a
  screen reader can read and which needs no special software. In the
  demo app the schema check and each quote's status are written as words
  (for example "exact" or "not_found"), not shown by color alone
  (`app/streamlit_app.py`). The app has not been tested with a screen
  reader or for color contrast, and it is English only. The users are
  analysts reading English-language US policy and market news, so the
  English-only limit matches the use case, but a team with other readers
  would need it addressed.

## 11. Use of AI during development

The assignment is AIAS Level 4 (Full AI). Tools used:

| Team member | Tools |
|---|---|
| Lashana Narayan | Claude Code (Anthropic), with Claude Opus 5.5 for the repository work; the model used for the 2026-11-22 work is VERIFY |
| Pranav Dhinakar | Claude Code with Claude Opus 5.5, for the repository skeleton and audit framework (`docs/devlog/2026-11-12-pranav-repo-setup.md`) |
| Deepika Shrestha | VERIFY: tools used for the evaluation notebook and report |

The application itself uses Llama 3.3 70B and 3.1 8B on Databricks; those
are the system under test, not development tools.

| Activity | How AI was used | Human role |
|---|---|---|
| Planning | Compared the proposal with the assignment and rubric, proposed simplifications (3 categories, 15 documents, dev/eval split), and interviewed the team lead on open decisions | Lashana made each decision |
| Organization profile | Drafted the Cascadia profile, category rule, and relevance scale | Reviewed and adopted by the team |
| Source collection | A Claude agent found, verified, downloaded, and extracted the 15 documents, with every URL fetched and checked before use | Team reviewed the selection |
| Code | Wrote the `signals/` package, the run and scoring notebooks, and the schema; ran local tests and the Databricks jobs | Lashana reviewed and ran the code |
| Prompts | Drafted v1 to v3; v3 rules were derived from observed v2 failures | Team reviewed |
| Labels | Drafted initial category and relevance labels with rationales for the 11 eval documents | Lashana reviewed and finalized; Deepika labeled independently |
| Repository | Built the skeleton, audit rules, CI and devlog templates | Pranav reviewed and committed |
| Documentation | Drafted this document and the appendix | Team edited |

**How AI output was verified.**
- Source URLs were fetched and checked, and the extracted text was
  spot-checked.
- Code was tested locally (offline tests run by CI) and in Databricks.
- A suspected text-encoding problem was investigated and turned out to be a
  display artifact, not a data error.
- Model outputs were read in full before prompt changes.
- Labels were reviewed by a second labeler, and agreement was measured
  before discussion (`eval/labeling_guide.md`).
- Every number in this document was recomputed from the committed run
  files.

**AI suggestions the team changed or rejected.**

1. **MKT03 relevance label.** The AI drafted Lashana's first label for MKT03
   (Pacific Clinics selects Netsmart) as Medium. Deepika labeled it High
   independently. After discussion the team overrode the AI draft and set
   High: Netsmart is a named competitor, and the customer is in California
   behavioral health, Cascadia BH's core segment. Every schema-valid
   configuration still rated MKT03 Medium, the same call the AI draft had
   made.
2. **The quote checker.** The AI wrote the original verifier
   (`signals.verifier`), which normalizes case, whitespace, curly quotes
   and dashes. Deepika did not rely on it alone and wrote a stricter one in
   her notebook: it matches whole words, ignores punctuation, handles
   ellipses explicitly, and rejects a near match whose numbers are not in
   the source. Comparing the two showed that the AI-written checker rejects
   faithful passages whose formatting differs from the source (REG02,
   DEC03), and that one v3 quote (MKT04) used an ellipsis that the prompt
   forbids. The team kept the conservative checker as the gate for the
   weekly brief and reports both results. VERIFY: Deepika to confirm this
   description.
3. **Evaluation scope.** After reviewing the course modules, the AI
   suggested adding an LLM-as-judge, a multi-criterion human rubric and
   automatic retries on rate limits. Lashana rejected all three: the
   automated checks and a short Yes/No and 1-to-5 human review already
   cover the assignment's criteria, and the extra work did not fit the
   timeline. The team later reversed the LLM-as-judge decision:
   Deepika added a judge (gpt-oss-120b) that scored the same 44 signals as
   the human review, reported in section 8. The other two suggestions
   stayed rejected.

VERIFY: each teammate confirms the sentences above that describe their own
work.

## 12. Recommendations for future improvement

- Tighten the relevance definitions (proposed rules and indirect payer changes are Medium) in a new prompt version written on the dev set, then re-run the evaluation.
- Keep an analyst check on every High signal, and do not use the 8B model for relevance judgments.
- Add a second human rater to the blind rating sheet, and give the LLM judge the organization profile before relying on it for triage.
- Set token prices to report dollar cost per document and per correct relevance rating.
- Expand the eval set (30 or more documents) and add a third labeler, so agreement statistics are meaningful.
- Add a model-based or human check of whether each quote *supports* its claim, not only whether it exists.
- Add date awareness so stale documents are rated lower in a weekly brief.
- Clarify the category rule for organizations with dual roles.
- Group related signals across documents into themes, for example "payers reducing prior authorization".
- Compare a larger or newer model (e.g., `databricks-qwen35-122b-a10b` or `databricks-gpt-oss-120b`) and quantify the quality and cost trade-off.

## 13. Hosted versus local deployment, optimization and cost

This section connects the project to the course outcomes on hosted and
self-hosted models, model optimization, cost and latency, and deployment.
All latencies are measured at the client and all token counts are as
reported by the serving endpoint or Ollama; both are unaudited.

### Hosted (Databricks) versus local (Ollama, quantized)

The production pipeline calls open-weight Llama models on hosted
Databricks endpoints. For comparison, the same V3 request on dev document
MKT01 was sent to `qwen3.5:9b-q4_K_M`, a 9B open-weight model quantized
to Q4_K_M, served by Ollama on a MacBook Pro laptop. One document
was run, so this is an illustration, not an evaluation.

| MKT01, V3 prompt | Latency (s) | Input / output tokens | Schema valid | Quote checks | Source |
|---|---|---|---|---|---|
| Llama 3.3 70B, Databricks, first call | 50.54 | 2,906 / 477 | yes | exact, exact | `eval/smoke/databricks_MKT01.json` |
| Llama 3.3 70B, Databricks, demo cache | 13.63 | 2,906 / 457 | yes | exact, exact | `app/demo_cache/MKT01_v3_meta-llama-3-3-70b-instruct_090c4932dc38cc81.json` |
| Llama 3.1 8B, Databricks, demo cache | 2.8 | 2,886 / 317 | yes | not_found | `app/demo_cache/MKT01_v3_meta-llama-3-1-8b-instruct_23ee928e74e02402.json` |
| Qwen 3.5 9B Q4_K_M, local, thinking on | 90.12 | 4,286 / 502 | yes | exact, near | `eval/smoke/ollama_MKT01.json` |
| Qwen 3.5 9B Q4_K_M, local, thinking off | 17.66 | 2,382 / 537 | no | exact, exact, exact | `eval/smoke/ollama_MKT01_nothink.json` |

What the comparison shows:

- **The local model works with the pipeline unchanged.** Ollama serves an
  OpenAI-compatible API, so the same `signals` code built the prompt,
  parsed the output and checked the quotes.
- **Thinking costs most of the local latency.** With thinking on, the
  model wrote 9,152 characters of reasoning before the JSON
  (`reasoning_chars` in the file) and took 90.12 s; the reported input
  count of 4,286 includes that reasoning, which is why it is higher than
  the 2,382 of the thinking-off call. With thinking off the call took
  17.66 s, but the output broke the schema: it wrote the category as
  "Market / technology", which is not an allowed value (`parse_error` in
  the file). The package's schema check caught it, and the brief would
  drop that signal.
- **Hosted latency varies with load.** The same 70B request took 50.54 s
  as a first call and 13.63 s later, and the two identical v3 70B
  evaluation runs averaged 22.0 s and 7.0 s per document
  (`eval/results_eval.csv`). Latency is a property of the endpoint's load
  as much as of the model.

### Quantization as the optimization example

Q4_K_M is a 4-bit quantization format from the llama.cpp family (GGUF),
which Ollama uses: most weights are stored in about 4 bits instead of 16,
with some layers kept at higher precision. Quantization trades a small
loss of accuracy for a model small enough to run on a laptop's memory and
fast enough to use. Here the quantized 9B model produced a schema-valid
signal with verified quotes in thinking mode, which is the quality bar
the pipeline needs, but one document cannot show how much accuracy the
quantization cost. A fair test would run the 11 evaluation documents
through the local model and score them like the hosted runs.

The project also uses two other optimizations. Model size: the 8B model
was the fastest configuration (3.7 s mean) at the cost of relevance (5/11
versus 7 or 8/11 for 70B, `eval/results_eval.csv`). Caching: the demo app
serves a repeated request from `app/demo_cache/` with no model call, which
removes both the cost and the latency of a repeat.

### Cost and tokens

Dollar cost was not computed: token prices were not set for the project,
and no vendor price list is used here. Cost is reported as tokens, which
is what a per-token endpoint charges for.

| Run (11 evaluation documents) | Input tokens | Output tokens | Mean latency (s) |
|---|---|---|---|
| v1 70B | 31,633 | 4,214 | 11.1 |
| v2 70B | 51,664 | 4,620 | 14.7 |
| v3 70B | 54,964 | 4,805 | 22.0 |
| v3 70B repeat | 54,964 | 4,869 | 7.0 |
| v3 8B | 54,744 | 4,418 | 3.7 |
| LLM judge, 44 signals (gpt-oss-120b) | 150,714 | 19,693 | 3.5 |

Run totals are the saved outputs of `notebooks/02_evaluation_deepika.ipynb`
(code cell 13) and `notebooks/03_llm_judge_deepika.ipynb` (code cell 3);
mean latencies are from `eval/results_eval.csv` and the judge notebook.
The organization profile is the main input cost: v2 and v3 send 4,697
and 4,997 input tokens per document on average against 2,876 for v1 (means in
`eval/results_eval.csv`). The 70B and 8B models used nearly the same
tokens, so the per-token price difference between them is the whole cost
difference. Judging 44 signals took about 2.7 times the input tokens of
generating 11 of them, because the judge reads the full source document
for every signal.

### Deployment options for this use case

The workload is small and periodic: a batch of about a dozen public
documents a week, read by a few analysts. The options:

| Option | Fits when | Costs and risks |
|---|---|---|
| Hosted pay-per-token endpoint (current: Databricks Foundation Model APIs) | Low, bursty volume; no hardware to manage | Pay per token; latency varies with shared load; documents leave the company's machines |
| Dedicated hosted endpoint (reserved capacity on the same platform) | High, steady volume or strict latency targets | A standing charge whether used or not; not justified at a dozen documents a week |
| Self-hosted open-weight model (Ollama or llama.cpp on a workstation or server, quantized) | Documents must not leave the network, or per-token cost must be zero | Hardware and upkeep; slower on a laptop (90.12 s per document with thinking on); the team must manage context size, model versions and schema reliability |
| Scheduled batch job plus a review app | Any of the above | The weekly run produces the brief offline; the app (`app/`) is where an analyst reviews held signals |

For Cascadia as described, the documents are public, the volume is low
and the 70B model judged relevance best in our tests, so a hosted
pay-per-token endpoint run as a weekly batch job, with the brief reviewed
in the app, is the best fit. A self-hosted quantized model becomes the
better choice if the pipeline is extended to internal or customer
documents that cannot be sent to a hosted service.

## 14. Sources

All sources are public. Text extracted from each is in `data/<split>/<doc_id>.txt`; metadata is in `data/manifest.csv`.

### Evaluation set (11 documents)

| ID | Category | Publisher | Date | Title |
|---|---|---|---|---|
| REG02 | Regulatory/policy | California Department of Health Care Services (DHCS) | 2023-11-20 | [BHIN 23-068: Updates to Documentation Requirements for all SMH, DMC, and DMC-ODS Services](http://web.archive.org/web/20240131030731id_/https://www.dhcs.ca.gov/Documents/BHIN-23-068-Documentation-Requirements-for-SMH-DMC-and-DMC-ODS-Services.pdf) (archived copy) |
| REG03 | Regulatory/policy | California State Legislature | 2024-09-28 | [SB 1120 (Becker), Health care coverage: utilization review (Chapter 879, Statutes of 2024)](https://leginfo.legislature.ca.gov/faces/billNavClient.xhtml?bill_id=202320240SB1120) |
| REG04 | Regulatory/policy | Centers for Medicare & Medicaid Services (CMS) | 2026-04-10 | [2026 CMS Interoperability Standards and Prior Authorization for Drugs Proposed Rule (CMS-0062-P) Fact Sheet](https://www.cms.gov/newsroom/fact-sheets/2026-cms-interoperability-standards-prior-authorization-drugs-proposed-rule) |
| PAY02 | Payer/UM | UnitedHealthcare | 2026-05-05 | [UnitedHealthcare cuts prior authorization requirements by 30 percent](https://www.unitedhealthgroup.com/newsroom/2026/2026-05-05-uhc-cuts-prior-authorization-requirements-by-30-percent.html) |
| PAY03 | Payer/UM | Aetna (CVS Health) | 2026-04-24 | [Aetna announces progress on industry leading efforts to simplify prior authorization](https://www.cvshealth.com/news/company-news/aetna-announces-progress-on-industry-leading-efforts-to-simplify-prior-authorization.html) |
| PAY04 | Payer/UM | UnitedHealthcare | 2026-04-20 | [UnitedHealthcare eliminates most medical prior authorizations, accelerates payments for key rural care hospitals and providers](https://www.unitedhealthgroup.com/newsroom/2026/2026-04-20-uhc-eliminates-most-medical-prior-authorizations-accelerates-payments-for-key-rural-care-hospitals-providers.html) |
| MKT02 | Market/technology | MCG Health (Hearst Health) | 2026-09-10 | [MCG and MHK partner on certified integration to streamline prior authorization (CMS-0057-F)](https://www.mcg.com/news-events/press-releases/mhk-mcg-partner-prior-authorization/) |
| MKT03 | Market/technology | Netsmart | 2026-07-21 | [Pacific Clinics Selects Netsmart to Advance Connected, Community-Based Care Across California](https://www.ntst.com/company/news/pacific-clinics-selects-netsmart-to-advance-connected-community-based-care-across-california) |
| MKT04 | Market/technology | Availity | 2026-11-16 | [Availity Extend Securely Opens the Nation's Largest Health Intelligence Network to Builders, Automation and AI Agents](https://www.availity.com/news/availity-extend-securely-opens-the-nations-largest-health-intelligence-network-to-builders-automation-and-ai-agents/) |
| DEC02 | Decoy | National Institutes of Health (NIH) | 2026-11-05 | [Two 'forever chemicals' associated with higher risk of aggressive breast cancer in NIH analysis](https://www.nih.gov/news-events/news-releases/two-forever-chemicals-associated-higher-risk-aggressive-breast-cancer-nih-analysis) |
| DEC03 | Decoy | Kaiser Permanente | 2024-09-17 | [Groundbreaking at new medical offices in Pueblo](https://about.kaiserpermanente.org/news/groundbreaking-at-new-medical-offices-in-pueblo) |

### Development set (4 documents, used for prompt iteration only)

| ID | Category | Publisher | Date | Title |
|---|---|---|---|---|
| REG01 | Regulatory/policy | Centers for Medicare & Medicaid Services (CMS) | 2024-01-17 | [CMS Interoperability and Prior Authorization Final Rule CMS-0057-F (Fact Sheet)](https://www.cms.gov/newsroom/fact-sheets/cms-interoperability-prior-authorization-final-rule-cms-0057-f) |
| PAY01 | Payer/UM | AHIP | 2026-04-07 | [Health Plans Reduce Prior Authorization, Support Continuity of Care and Enhanced Consumer Communications](https://www.ahip.org/news/articles/health-plans-reduce-prior-authorization-support-continuity-of-care-and-enhanced-consumer-communications) |
| MKT01 | Market/technology | Cohere Health | 2026-10-20 | [Cohere Health Unifies Medical and Drug Utilization Management into One Precision AI Platform](https://www.coherehealth.com/news/cohere-unifies-medical-drug-utilization-management) |
| DEC01 | Decoy | U.S. Food and Drug Administration (FDA) | 2026-11-18 | [FDA Approves First Drug to Treat Neurological Symptoms of Type 3 Gaucher Disease](https://www.fda.gov/news-events/press-announcements/fda-approves-first-drug-treat-neurological-symptoms-type-3-gaucher-disease) |
