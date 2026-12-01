# Healthcare Market Intelligence & Strategic Signal Assistant

**Team 7:** Lashana Narayan, Deepika Shrestha, Pranav Dhinakar
**Course:** MS-AAI 530 Large Language Models, University of San Diego. Final Project 7.1.
**Status:** Draft for team review. Design, data, prompt iteration and the evaluation runs are complete. Items marked **VERIFY** need a teammate's confirmation. The prompts, test cases, criteria and selected outputs are collected in `docs/APPENDIX.md`.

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
| Main model | `databricks-meta-llama-3-3-70b-instruct` (Meta Llama 3.3 70B Instruct, open-weight, 128K context) |
| Comparison model | `databricks-meta-llama-3-1-8b-instruct` (Llama 3.1 8B), running the final prompt |
| Settings | Temperature 0; maximum 2,500 output tokens; JSON schema enforced through `response_format` for prompts v2 and v3 |
| Credentials | None in code. The notebook authenticates as the signed-in Databricks user. |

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
| Example outputs | `docs/examples/` |

## 7. Test cases and evaluation design

**Dataset.** There are 15 real, public documents (Section 13): 4 for development (prompt iteration) and 11 for evaluation, which are never used to tune prompts. Each split covers all three categories plus deliberately low-relevance **decoy** documents. The decoys test whether the system can tell interesting healthcare news from news that matters to Cascadia.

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
| Unsupported claims | Human: does the signal state any fact not in the source? (Yes/No) |
| Usefulness | Human: 1–5 rating for an analyst |
| Consistency | v3 run twice; same category and relevance both times? |
| Cost and latency | Automatic: tokens and seconds per document |

**Runs:**
- v1, v2, and v3 on the 70B model.
- v3 repeated on the 70B model, for consistency.
- v3 on the 8B model.

That's about 55 calls. With 11 cases, results are reported as counts with a per-document table, and small differences are not treated as meaningful.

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

Deepika Shrestha ran the evaluation on 2026-11-28 after sealing the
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
   free-text fields found no invented numbers or months. One flagged name
   ("California State Legislature", REG03) is probably a fair paraphrase.
   VERIFY by hand.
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
so the per-token price difference is the main cost difference. Dollar cost
was not computed because token prices were not set. Latency varied with
endpoint load (22.0 s and 7.0 s for the same configuration) and should not
be used to rank models.

**Recommendation** (from Deepika Shrestha's report). Use the v3 70B
pipeline with the quote-verification gate for the weekly brief, keep an
analyst check on relevance (especially High items), and do not use the 8B
model for relevance judgments. Tighten the relevance definitions (for
example, proposed rules and indirect payer changes are Medium) in a new
prompt version written on the dev set, and re-test.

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
- **Human review not completed.** The unsupported-claims and usefulness
  ratings were not entered (VERIFY), so those two criteria rely on the
  automated checks and the dev-set reading.
- **Not deterministic.** Temperature 0 did not guarantee identical output:
  one of 11 documents changed relevance between identical runs.
- **Cost not measured in dollars.** Tokens are logged, but token prices were
  not set, so cost is compared by tokens only.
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
   behavioral health, Cascadia BH's core segment. Every model configuration
   still rated MKT03 Medium, the same call the AI draft had made.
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
   timeline.

VERIFY: each teammate confirms the sentences above that describe their own
work.

## 12. Recommendations for future improvement

- Tighten the relevance definitions (proposed rules and indirect payer changes are Medium) in a new prompt version written on the dev set, then re-run the evaluation.
- Keep an analyst check on every High signal, and do not use the 8B model for relevance judgments.
- Complete the human review of unsupported claims and usefulness.
- Set token prices to report dollar cost per document and per correct relevance rating.
- Expand the eval set (30 or more documents) and add a third labeler, so agreement statistics are meaningful.
- Add a model-based or human check of whether each quote *supports* its claim, not only whether it exists.
- Add date awareness so stale documents are rated lower in a weekly brief.
- Clarify the category rule for organizations with dual roles.
- Group related signals across documents into themes, for example "payers reducing prior authorization".
- Compare a larger or newer model (e.g., `databricks-qwen35-122b-a10b` or `databricks-gpt-oss-120b`) and quantify the quality and cost trade-off.

## 13. Sources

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
