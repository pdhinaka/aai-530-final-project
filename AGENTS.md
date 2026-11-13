# Agent instructions

These instructions apply to every coding agent working in this repository,
whatever tool a teammate uses.

## Project

This repository holds a team project for AAI-530 Large Language Model
Engineering: an LLM-enabled assistant that turns healthcare market
documents into structured, evidence-grounded strategic signals and a weekly
brief. The work proceeds as a relay of stages, each with one owner.
`README.md` describes the project and setup; `docs/ROADMAP.md` gives the
current stage and its exit criteria.

## Before you start

Read `docs/ROADMAP.md` to find the current stage and its owner. Read the
latest handoff note in `docs/handoff/`. Read the devlog entries in
`docs/devlog/` from the current stage. Work only within the current stage
unless the human you are working with says otherwise.

## Repository map

- `signals/`: the Python package (schema, model client, verifier, brief).
- `configs/`: per-company configuration, one subfolder per company.
- `prompts/`: versioned prompt files and `CHANGELOG.md`.
- `data/`: source documents, `manifest.csv`, `dev/` and sealed `eval/`.
- `eval/`: evaluation code, label files and committed runs in `runs/`.
- `app/`: the demo application.
- `notebooks/`: notebooks that import the `signals` package.
- `tests/`: automated tests run by CI.
- `docs/`: roadmap, devlog, decisions, handoff notes, setup brief, final
  documentation.
- `.github/`: pull request template and CI workflows.

## Hard rules

- Never commit, print or log API keys. Read `.env` by variable name only.
- Never open, read or quote files under `data/eval/` or evaluation label
  files while writing or revising prompts, profiles, taxonomies, relevance
  rules, schemas or examples. Follow the sealing rule in `CONTRIBUTING.md`.
- Never edit a prompt version that has been evaluated. Create a new version
  and log it in `prompts/CHANGELOG.md`.
- Never edit files in `eval/runs/` after the run that produced them.
- Never invent results, numbers, citations, quotes or source content. Every
  number in documentation must come from a committed run or a command whose
  output is recorded. Mark anything unverified `VERIFY`.
- Never present your own judgment as a teammate's. Draft it and say which
  sentences the human must confirm.
- Never add AI authorship to commits, pull requests or files: no co-author
  trailers, session links or "generated with" lines. The human teammate is
  the author.
- Do not push, force-push, rewrite history, or change remotes or branch
  settings. The human does that.
- Never edit another person's devlog entry, decision record or handoff
  note. Add a new entry instead.
- Do not modify anything under `docs/setup/`.

## Logging protocol (required)

Before a session that changed the repository ends:

1. Write a devlog entry in `docs/devlog/` from `docs/devlog/_TEMPLATE.md`,
   named `YYYY-MM-DD-<firstname>-<topic>.md`.
2. Update the status lines in `docs/ROADMAP.md` if a stage or exit
   criterion changed.
3. Write a decision record in `docs/decisions/` from
   `docs/decisions/_TEMPLATE.md` for any decision that changes scope,
   design, data, prompts or evaluation.

Show the human the devlog entry and ask them to review it. The entry
records that they did.

## Checks

Run `ruff check .` and `python -m pytest` before finishing. Record the
result in the devlog entry.

## Writing style for repository documents

Write directly and factually. No emoji, no unfiltered conversation
transcripts, nothing personal. The instructor will read these files.
