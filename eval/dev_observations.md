# Dev-set observations (prompt iteration log)

Dev set: REG01 (CMS-0057-F fact sheet), PAY01 (AHIP prior-auth update), MKT01 (Cohere Health launch), DEC01 (FDA rare-disease drug approval; decoy).
Model: `databricks-meta-llama-3-3-70b-instruct`, temperature 0. Raw runs are in `eval/runs/`. Dates are Pacific time; run IDs use UTC.

## Round 1: v1 vs. v2 (2026-11-22)

| Doc | v1 valid? | v1 category / relevance | v2 valid? | v2 category / relevance | v2 quotes verified |
|---|---|---|---|---|---|
| REG01 | No | Regulatory/policy / High | Yes | Regulatory/policy / High | 1/2 |
| PAY01 | No | Payer/UM / High | Yes | Payer/UM / High | 2/2 |
| MKT01 | No | Market/technology / High | Yes | Market/technology / High | 2/2 |
| DEC01 | No | Regulatory/policy / **High** | Yes | Regulatory/policy / **Low** | 2/2 |

### v1 problems, fixed by v2
- **No organization context, so no judgment of relevance.** v1 rated the decoy (a rare-disease drug approval) High. With the Cascadia profile, v2 rated it Low.
- **Output didn't match the expected format.** All four v1 outputs failed validation because `affected_products` listed generic items ("Electronic health records", the drug's name) instead of Cascadia products. v1 also wrapped its JSON in code fences. v2's enforced schema made every output valid.

### v2 problems, which drove the v3 rules
1. **Edited quote (REG01).** The model rewrote the start of a sentence and presented it as a quote ("Impacted payers are required to implement..." versus the source's "(collectively 'impacted payers') are required to implement..."). The quote verifier flagged it (score 0.50). → v3 rule 3: copy quotes exactly, as one contiguous passage.
2. **Quote doesn't support its claim (PAY01).** The claim "affirmed improvements in continuity of care and enhanced communications" was paired with a quote about only the 90-day transition period. → v3 rule 4.
3. **Confident, one-sided interpretation (PAY01).** v2 reasoned that payers eliminating 11% of prior authorizations "may lead to increased demand for Cascadia Auth" and rated it Opportunity only. Fewer prior authorizations could just as plausibly mean lower volume for a prior-auth vendor. → v3 asks for an explicit "Interpretation:", weighing both directions, hypothesis language, and "Insufficient evidence" when appropriate.
4. **Vague monitoring items (REG01, PAY01).** For example, "Potential updates to Cascadia's products" and "The impact of these changes on Cascadia's customers." → v3 requires each item to name a dated milestone, an organization's next step, or a specific open question.

The proposal's grounding rules (no invented competitors, requirements, statistics, customer behavior, or financial impacts) were added in v3 as rules 1–2.

## Round 2: v3 on the dev set (2026-11-22)

| Doc | Valid? | Category / relevance | Opportunity/risk | Quotes verified |
|---|---|---|---|---|
| REG01 | Yes | Regulatory/policy / High | Both (v2: Opportunity) | 1/2 |
| PAY01 | Yes | Payer/UM / High | Opportunity | 1/1 |
| MKT01 | Yes | Market/technology / High | Both | 2/2 |
| DEC01 | Yes | Regulatory/policy / Low | Neither | 1/1 |

### What improved
- **Interpretation is labeled and hedged.** Every `business_impact` starts with "Interpretation:" and uses hypothesis language ("could", "worth assessing whether").
- **Weighing both directions.** REG01 moved from Opportunity to Both. MKT01 now names the competitive risk (Cohere's broader platform could win health plan contracts) and a response.
- **Decoy handled honestly.** DEC01 says "Insufficient evidence" instead of inventing an industry impact.

### What didn't improve (limitations)
1. **The edited REG01 quote persists.** It's the same rewritten sentence start, scoring 0.50, despite the explicit "copy exactly" rule. Prompt rules alone don't guarantee verbatim quotes, so the code-based verifier is needed as a safety net to flag quotes for human review.
2. **PAY01 is still one-sided.** It still rates the prior-auth reduction an Opportunity because of "increased demand", although it now adds "worth assessing whether the 11% reduction will lead to changes in customer requirements."
3. **Monitoring items are only partly concrete.** "Implementation of additional components of the commitments in 2027" is good. "Cascadia's response to this development" is still vague.
4. **Fewer quotes.** PAY01 and DEC01 dropped from 2 quotes to 1. The stricter rules may make the model cite less instead of citing better.
5. **"Insufficient evidence" is over-applied on the decoy.** For DEC01 the impact is clearly *none*, not unknown.
