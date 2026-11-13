# 01 Project context

## The course and the assignment

AAI-530-02 Large Language Model Engineering, University of San Diego, MS in
Applied Artificial Intelligence, fall 2026. Final Project 7.1, "Design an LLM
Application", is a team project worth 260 points, due Monday December 7, 2026
at 11:59 pm PT.

The application must serve a defined user need, integrate an LLM, customize
prompts or instructions, include at least one feature beyond basic prompting
(context handling, an evaluation process, or safety features), be tested
against a small set of cases, and be documented with an AI use and ethics
reflection. A recorded 10 to 15 minute presentation includes a live demo of at
least 5 minutes.

### Rubric

| Criterion | Weight | Points |
| --- | --- | --- |
| GitHub repository | 25% | 65 |
| Project documentation | 25% | 65 |
| Prompt and testing appendix | 20% | 52 |
| AI use and ethical reflection | 10% | 26 |
| Presentation and demo | 20% | 52 |

The repository row expects final files, prompts, sample inputs and outputs,
testing materials, and a README covering purpose, structure, setup, usage,
required tools and services, the model or API, major files, known
limitations, and steps for the instructor to run or review the work. No API
keys or private data may be committed; the README names the required
environment variables instead.

The AI use row expects the team to name the tools used and show how the team
verified, modified or rejected AI suggestions. The audit protocol in
`03-audit-protocol.md` exists to produce that evidence as the work happens.

## The project

Working title: Healthcare Regulation Surveillance: Healthcare Market
Intelligence and Strategic Signal Assistance.

An LLM-enabled market intelligence assistant reads a curated set of healthcare
source documents and turns each relevant development into a structured,
evidence-grounded strategic signal. Each signal states what happened,
classifies the signal, assesses potential business impact, identifies
opportunities or risks, cites the supporting source passage, and names what to
monitor or investigate next. Signals roll up into a weekly brief.

Research question: can an LLM consistently turn healthcare market information
into evidence-grounded strategic signals, and how much do structured output
and grounding constraints reduce unsupported claims?

Intended users: product strategy and market intelligence analysts at a
healthcare software company in clinical decision support or utilization
management (primary); leaders in healthcare analytics, clinical content and
AI-enabled health products (secondary).

Signal categories in the proposal: Regulatory / policy; Payer / utilization
management; Competitive; Technology / AI; Clinical / healthcare trends.

Planned sources: CMS, ONC, FDA, major payer announcements, selected
competitors and adjacent vendors, MedPAC, and one or two healthcare
publications. Roughly 30 to 40 documents, about six per category, plus five
intentionally ambiguous or low-relevance documents.

Planned pipeline: load source, prompt with the organization profile and an
output schema, produce a JSON signal, check the cited evidence in code,
produce a weekly brief. Fixed temperature, logged model version, every run
saved.

Planned evaluation: prompt V1, V2 and V3 (V3 adds grounding and safety
rules), scored on classification, relevance agreement, evidence grounding,
hallucination, business-impact usefulness and consistency across repeated
runs, against labels set by two team members.

Design intent added by Pranav on 2026-11-12: the system should be
configurable so it could be packaged for other companies. Company-specific
material (organization profile, category taxonomy, relevance rules, source
list, brief format) belongs in a per-company configuration folder, not in
code. The skeleton reserves that structure; the team decides how far to build
it.

## Team and ownership

The team keeps the relay structure from the proposal. Each owner has
creative control of their stage. Pranav consolidates the work into one
application at the end, with end-to-end use-case testing.

| Stage | Proposal week | Owner | Work in the proposal |
| --- | --- | --- | --- |
| 0 | before week 1 work | Pranav Dhinakar | Repository skeleton and audit framework (this setup) |
| 1 | weeks 1 and 2 | Lashana Narayan | Organization profile, source collection, test-set labeling, API pipeline, V1 and V2 prompts, JSON schema |
| 2 | weeks 3 and 4 | Deepika Shrestha | V3 prompt, quote verifier, evaluation harness, full evaluation runs, results table, weekly-brief output |
| 3 | week 5 | Pranav Dhinakar | Consolidation into one application, end-to-end testing, documentation, appendix, reflection, GitHub |
| 4 | week 5 | All | Recorded presentation and submission |

Course check-in dates (Mondays, 11:59 pm PT): November 16 (Module 4 check-in
and Assignment 4.2 status form), November 23, November 30, and the final
submission with the peer evaluation on December 7. The team sets stage end
dates; the setup agent does not invent them.

## Repository

Private GitHub repository `github.com/pdhinaka/aai-530-final-project`, owned by
Pranav. Local clone at
`/Users/pranavdhinakar/Documents/LLM-Engineering/aai-530-final-project`,
branch `main`, no commits at setup time, remote `origin` over SSH. Pranav
commits, pushes and adds collaborators himself.
