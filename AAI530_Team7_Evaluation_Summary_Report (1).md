# Evaluation Summary Report
**AAI-530 Team 7: Strategic-Signal Extraction for Cascadia Clinical Decisions**
Author: Deepika Shrestha | Date: 28 November 2026

## 1. Objective
Test whether an LLM can convert a news, regulatory or market document into a structured, trustworthy strategic signal (category, relevance, summary, rationale, impact, evidence quotes) for a fictional healthcare software company, and roll those signals into a weekly brief.

## 2. Design
- **Data:** 4 development documents (prompt iteration only) and 11 sealed evaluation documents.
- **Gold standard:** two independent human labelers (Deepika, Lashana), then reconciliation.
- **Configurations (55 calls):** v1-70B, v2-70B, v3-70B, v3-70B-repeat, v3-8B on 11 documents each.
- **Safeguards:** eval set hashed and sealed; prompts, schema, endpoints and temperature (0.0) frozen before the run; labels made blind to model output.
- **Metrics:** valid structured output, exact category and relevance match, strict evidence-quote verification, repeat-run consistency, claim-grounding check, error taxonomy.

## 3. Label reliability
| Field | Agreement | Cohen's kappa | Disagreement |
|---|---|---|---|
| Category | 10/11 | 0.86 | DEC03: Payer/UM vs Market/technology |
| Relevance | 10/11 | 0.86 | MKT03: High vs Medium |

Both disagreements were discussed and reconciled to **DEC03 = Market/technology** and **MKT03 = Medium**. The final gold standard has 4 High, 5 Medium and 2 Low documents. The independent files were kept unchanged so agreement could be reported honestly.

## 4. Model results (11 evaluation documents)
| Metric | v1-70B | v2-70B | v3-70B | v3-70B repeat | v3-8B |
|---|---|---|---|---|---|
| Valid output | 0/11 | 11/11 | 11/11 | 11/11 | 11/11 |
| Category correct | 0/11 | 11/11 | 11/11 | 11/11 | 11/11 |
| Relevance exact | 0/11 | 8/11 | 8/11 | 9/11 | 6/11 |
| Quotes verified | 21/24 | 22/22 | 21/21 | 20/20 | 21/21 |
| Docs with no errors | 0/11 | 7/11 | 7/11 | 8/11 | 6/11 |
| Mean latency (s) | 11.1 | 14.7 | 22.0 | 7.0 | 3.7 |

Run-to-run consistency (v3-70B): 10/11 identical.

## 5. Interpretation
1. **The prompt and schema work.** v1 failed the schema on all 11 documents, so its 0/11 accuracy means no usable output, not wrong answers. v2 and v3 fixed this completely.
2. **Category is solved at this scale.** Every valid configuration classified 11/11, including the 8B model.
3. **Relevance is the hard part.** The 70B model gets 8 or 9 of 11 exact; the 8B model gets 6 of 11. All High and Low documents were rated correctly by the 70B model. Every miss was a Medium document rated High (REG04, PAY03, MKT04), so the models over-state urgency when a document mentions prior authorization or a named competitor.
4. **Model size matters for judgment.** The 8B model was the only one to over-rate a decoy (DEC02, NIH study rated Medium) and also mis-rated PAY04.
5. **Quote faithfulness is strong once prompts are fixed.** All 3 rejected quotes came from v1 (one invented sentence for REG04, two altered long passages for MKT04). v2, v3 and the 8B model had none.
6. **Claim grounding.** No invented numbers or months. One flagged name ("California State Legislature", REG03) is probably fair paraphrase and should be confirmed by hand.
7. **v2 versus v3 is a tie** (8/11 each), and MKT04 flipped between two identical v3 runs. A one-document difference is noise, not evidence of improvement.
8. **Weekly brief.** v3-70B produced 9 High/Medium signals, all with verified quotes and none held for review. However, 3 of the 9 are shown as High when the gold standard says Medium, so analysts should read relevance as an upper bound.

## 6. Recommendation
Use the v3-70B pipeline with the quote-verification gate for the weekly brief, keep an analyst check on relevance (especially for High items), and do not use the 8B model for relevance judgments. Tighten the relevance definitions in the prompt (e.g., proposed rules and indirect payer changes are Medium) and re-test.

## 7. Limitations
- Only 11 evaluation documents and 2 labelers; one document is about 9 percentage points, and kappa is unstable at this size.
- The gold standard was reconciled after disagreement, so scores are against an agreed label, and the two boundary documents could reasonably go either way.
- Cost was not computed (token prices were left unset). Latency differences (22.0 s vs 7.0 s for the same configuration) reflect endpoint load and should not be used to rank models.
- Quote checks prove a quote exists, not that the interpretation is correct; the grounding check is a heuristic.
- Temperature 0 did not guarantee identical output.
- Figures come from the last saved run in the Databricks workspace; re-run the notebook there to confirm before final submission.
