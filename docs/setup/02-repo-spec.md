# 02 Repository specification

The skeleton sets conventions and gives every piece of future work a place. It
does not make design decisions that belong to Lashana (stage 1) or Deepika
(stage 2). When in doubt, write a folder README that explains what belongs
there and leave the implementation out.

## Target tree

```
aai-530-final-project/
├── README.md
├── AGENTS.md
├── CLAUDE.md
├── CONTRIBUTING.md
├── CODEOWNERS
├── pyproject.toml
├── environment.yml
├── .env.example
├── .gitignore
├── .github/
│   ├── pull_request_template.md
│   └── workflows/
│       ├── ci.yml
│       └── devlog-check.yml
├── signals/
│   └── __init__.py
├── configs/
│   ├── README.md
│   └── corvane/
│       └── profile.md
├── prompts/
│   ├── README.md
│   └── CHANGELOG.md
├── data/
│   ├── README.md
│   ├── manifest.csv
│   ├── dev/.gitkeep
│   └── eval/README.md
├── eval/
│   ├── README.md
│   └── runs/.gitkeep
├── app/README.md
├── notebooks/README.md
├── tests/
│   └── test_smoke.py
└── docs/
    ├── README.md
    ├── ROADMAP.md
    ├── devlog/
    │   ├── _TEMPLATE.md
    │   └── 2026-11-12-pranav-repo-setup.md
    ├── decisions/
    │   ├── _TEMPLATE.md
    │   └── 0001-relay-structure.md
    ├── handoff/
    │   ├── _TEMPLATE.md
    │   ├── lashana.md
    │   └── deepika.md
    └── setup/            (already present; do not modify)
```

Files under `docs/` that the audit protocol defines (`AGENTS.md`, `CLAUDE.md`,
`ROADMAP.md`, devlog, decisions, handoff, PR template, devlog check) are
specified in `03-audit-protocol.md`. Everything else is specified below.

## Root files

### README.md

Sections, in this order:

1. Title and a two-sentence purpose statement drawn from
   `01-project-context.md`.
2. Status: one line saying the repository is at stage 0 (skeleton) and
   pointing to `docs/ROADMAP.md`.
3. Team: the three names and the stage each owns.
4. Repository structure: a short table of top-level folders and their
   purpose.
5. Setup: two subsections, conda and venv, each with exact commands. Conda
   uses `conda env create -f environment.yml`, then
   `conda activate aai530-final`, then `pip install -e ".[dev]"`. Venv uses
   `python3.12 -m venv .venv`, activation, then `pip install -e ".[dev]"`.
6. Environment variables: a table with `ANTHROPIC_API_KEY` (required for any
   model call) and a note to copy `.env.example` to `.env`. Each teammate
   uses their own key.
7. Running checks: `ruff check .` and `python -m pytest`.
8. How we work: two sentences pointing to `CONTRIBUTING.md` and `AGENTS.md`.
9. Known limitations: one line saying this section is filled in during
   stage 3.

Do not write usage instructions for code that does not exist yet.

### CONTRIBUTING.md

Covers, in prose with short lists only where a list is clearer:

- Branches: work on short-lived branches named `<firstname>/<topic>`, for
  example `lashana/sources-manifest`. `main` must always pass CI.
- Pull requests: every change reaches `main` through a pull request
  reviewed by one other teammate. The PR template must be filled in.
- Commits: plain descriptive messages. Commits are authored by the human
  teammate. No AI co-author trailers, session links or "generated with"
  lines.
- Secrets: never commit `.env` or any key. If a key is committed by mistake,
  rotate it immediately and tell the team.
- Test-set sealing: documents and labels under `data/eval/` and eval label
  files are sealed. Nothing that shapes model behavior (prompts, category or
  relevance definitions, organization profiles, few-shot examples, schema
  descriptions) may be written or revised while looking at sealed items.
  Iterate on `data/dev/` only. Write the labeling guide before labeling,
  label the evaluation set once, and freeze the labels before any model
  output on it exists. Never revise a prompt after seeing evaluation results;
  make the change on the dev set and record it as a new prompt version.
- Logging: every working session that changes the repository adds a devlog
  entry, as defined in `AGENTS.md`.
- Style: Python 3.12, PEP 8 at 79 characters enforced by ruff.

### CODEOWNERS

Map paths to owners with placeholder handles that Pranav replaces:
`@PRANAV_GITHUB`, `@LASHANA_GITHUB`, `@DEEPIKA_GITHUB`. Default owner for
everything is Pranav. `data/`, `configs/` and `prompts/` add Lashana.
`eval/` adds Deepika. Put a comment line at the top saying the handles are
placeholders. (Comments inside CODEOWNERS are fine; the no-comment rule
applies only to shell commands given to Pranav.)

### pyproject.toml

- Build backend setuptools. Project name `aai530-signals`, version `0.0.1`,
  `requires-python = ">=3.12"`, package `signals`.
- Runtime dependencies: `anthropic`, `pydantic>=2`, `python-dotenv`.
- Optional `dev` extra: `pytest`, `ruff`.
- Ruff config: `line-length = 79`, `target-version = "py312"`.
- Pytest config: `testpaths = ["tests"]`.
- No version pins beyond the pydantic major. Stage owners pin what they need.

### environment.yml

Env name `aai530-final`, channel `conda-forge`, `python=3.12` and `pip`. No
other packages; the pip install of the project brings the rest.

### .env.example

One line: `ANTHROPIC_API_KEY=`.

### .gitignore

Python bytecode and caches, `.venv/`, `.env`, `.DS_Store`,
`.ipynb_checkpoints/`, `.pytest_cache/`, `.ruff_cache/`, `*.egg-info/`,
`build/`, `dist/`, and `cache/` (local development cache of model calls).
Do not ignore `eval/runs/`; committed evaluation runs are part of the
evidence.

## Package and tests

### signals/__init__.py

A one-line module docstring naming the package's purpose and
`__version__ = "0.0.1"`. Nothing else. The modules (schema, model client,
verifier, brief) are written by the stage owners.

### tests/test_smoke.py

One test that imports `signals` and asserts `__version__` is a non-empty
string. No network, no API key.

## Folders with README stubs

Each README is one or two short paragraphs: what belongs in the folder, who
owns it in the relay, and any rule that applies there. Required content:

- `configs/README.md`: one subfolder per company the system is configured
  for. Company-specific material lives here, not in code or prompt text:
  organization profile, category taxonomy, relevance rules, source list,
  brief format, model settings. Shared grounding and safety rules are not
  configurable and do not belong here. A configuration is frozen before any
  evaluation labeling for that company. `corvane/` is a placeholder for the
  first company; its profile is a draft for Lashana to replace or revise in
  stage 1.
- `prompts/README.md`: prompt versions live here as separate files (for
  example `v1.md`). A version is never edited after it has been evaluated; a
  change produces a new version. `CHANGELOG.md` records each version, the
  date, the author and the dev-set observation that motivated it.
- `prompts/CHANGELOG.md`: a heading and an empty table with columns
  Version, Date, Author, Change, Motivating dev-set observation.
- `data/README.md`: documents are listed in `manifest.csv`. `dev/` holds
  documents for prompt iteration; `eval/` holds the sealed evaluation set.
  Government documents (CMS, ONC, FDA, MedPAC) may be stored as full text.
  Documents from payers, vendors and publications are stored as a URL plus a
  short excerpt, not the full article.
- `data/manifest.csv`: header row only:
  `doc_id,title,source,url,published,retrieved,category,split,license,notes`.
- `data/eval/README.md`: states that this folder is sealed under the rule
  in `CONTRIBUTING.md`, and that anyone writing prompts, profiles or
  definitions must not open it.
- `eval/README.md`: evaluation code, label files and results go here.
  `runs/` holds committed outputs of every evaluation run, one file per run,
  never edited after the run.
- `app/README.md`: the demo application goes here. Framework not chosen.
- `notebooks/README.md`: notebooks import the `signals` package rather than
  copying code.
- `docs/README.md`: map of `docs/`: `ROADMAP.md`, `devlog/`, `decisions/`,
  `handoff/`, `setup/`, and a note that the final documentation, appendix
  and ethics reflection are written here in stage 3.

## configs/corvane/profile.md (placeholder content)

Write this file with a first line `> Placeholder organization profile,
drafted 2026-11-12. Stage 1 owner replaces or revises it before any
evaluation labeling.` followed by this text unchanged:

```
# Corvane Health, Inc. (fictional)

## Who we are
Corvane is a mid-sized healthcare software company. Our tools help health
plans and hospitals decide whether care is medically appropriate and whether
it needs prior authorization. Customers use them to approve, pend or route
requests for imaging, surgery, post-acute care and specialty drugs.

## Products
- Corvane Criteria: a library of evidence-based clinical guidelines that
  reviewers use to judge medical necessity, updated quarterly by an in-house
  physician and nurse content team. Core revenue line.
- Corvane Authorize: a prior-authorization workflow platform for health
  plans: intake, auto-approval rules, reviewer queues and decision letters.
  FHIR-based prior-authorization APIs are in development.
- Corvane Assist (beta): an AI feature inside Authorize that reads attached
  clinical notes, summarizes them against the relevant criteria and suggests
  a determination for a human reviewer. It never issues denials on its own.

## Customers
Regional and mid-sized health plans, mostly Medicare Advantage and Medicaid
managed care, plus a growing number of hospital utilization review
departments. Multi-year licenses; renewals depend on keeping pace with
regulatory change and proving reviewer time savings.

## Strategic priorities (next 18 months)
1. Help customers comply with federal prior-authorization requirements
   (decision timeframes, required APIs, public reporting) and win plans that
   need to comply.
2. Move Corvane Assist from beta to general availability without regulatory
   or reputational trouble around AI in coverage decisions.
3. Defend Criteria against rival guideline products and payer-built
   criteria.
4. Expand into hospital utilization review and specialty pharmacy
   authorization.

## Competitors and adjacent players
Established guideline vendors (InterQual, MCG), prior-authorization
automation startups (for example Cohere Health), payer-provider connectivity
platforms (for example Availity), EHR vendors adding prior-authorization
features (Epic, Oracle Health), and large payers building in-house tools.
VERIFY current ownership and product names before this list is frozen.

## What matters to us
- High: a change that alters what our customers must do or buy within about
  two years, a competitor move aimed at our core products, or a policy that
  affects AI in coverage or utilization decisions.
- Medium: a trend or proposal that could shape our roadmap but has no firm
  requirement or date, or a move by an adjacent vendor.
- Low or not a signal: general health news and deals with no link to
  utilization management, clinical decision support, prior authorization or
  our customers' workflows.

## Reader
A product strategy analyst who reports to the VP of Product and briefs the
leadership team weekly. Needs what changed, why it matters to Corvane, and
what to investigate. Does not need legal interpretation.
```
