# 03 Audit protocol

The team will hand the instructor an audit of how the repository was built:
who did what, with which AI tools, how the work was checked, and why the
project took the shape it did. This protocol produces that record as the
work happens. It applies equally to humans and to every coding agent any
teammate uses.

The record has five parts:

| Part | Location | Answers |
| --- | --- | --- |
| Git history and pull requests | GitHub | What changed, when, reviewed by whom |
| Roadmap | `docs/ROADMAP.md` | Which stage the project is in and what each stage must deliver |
| Devlog | `docs/devlog/` | Who did each piece of work, with which tool, and how it was verified |
| Decision records | `docs/decisions/` | Why the project looks the way it does |
| Handoff notes | `docs/handoff/` | What each stage owner leaves for the next stage |

## AGENTS.md

`AGENTS.md` at the repository root is the instruction file for every coding
agent, whatever tool a teammate uses. Write it in direct imperative prose.
Required sections:

1. **Project**: three sentences on what the project is, pointing to
   `README.md` and `docs/ROADMAP.md`.
2. **Before you start**: read `docs/ROADMAP.md` to find the current stage
   and its owner, read the latest handoff note, and read the devlog entries
   from the current stage. Work only within the current stage unless the
   human you are working with says otherwise.
3. **Repository map**: one line per top-level folder.
4. **Hard rules**:
   - Never commit, print or log API keys. Read `.env` by variable name only.
   - Never open, read or quote files under `data/eval/` or evaluation label
     files while writing or revising prompts, profiles, taxonomies,
     relevance rules, schemas or examples. Follow the sealing rule in
     `CONTRIBUTING.md`.
   - Never edit a prompt version that has been evaluated. Create a new
     version and log it in `prompts/CHANGELOG.md`.
   - Never edit files in `eval/runs/` after the run that produced them.
   - Never invent results, numbers, citations, quotes or source content.
     Every number in documentation must come from a committed run or a
     command whose output is recorded. Mark anything unverified `VERIFY`.
   - Never present your own judgment as a teammate's. Draft it and say which
     sentences the human must confirm.
   - Never add AI authorship to commits, pull requests or files (no
     co-author trailers, session links or "generated with" lines). The human
     teammate is the author.
   - Do not push, force-push, rewrite history, or change remotes or branch
     settings. The human does that.
   - Never edit another person's devlog entry, decision record or handoff
     note. Add a new entry instead.
   - Do not modify anything under `docs/setup/`.
5. **Logging protocol (required)**: before a session that changed the
   repository ends, write a devlog entry from `docs/devlog/_TEMPLATE.md`,
   update the status lines in `docs/ROADMAP.md` if a stage or exit
   criterion changed, and write a decision record for any decision that
   changes scope, design, data, prompts or evaluation. Show the human the
   entry and ask them to review it; the entry records that they did.
6. **Checks**: run `ruff check .` and `python -m pytest` before finishing,
   and record the result in the devlog entry.
7. **Writing style for repository documents**: direct and factual, no
   emoji, no unfiltered conversation transcripts, nothing personal. The
   instructor will read these files.

## CLAUDE.md

Claude Code reads `CLAUDE.md`, not `AGENTS.md`. Write `CLAUDE.md` as exactly
these two lines so both tools follow the same rules:

```
# Project instructions
@AGENTS.md
```

## docs/ROADMAP.md

Opening paragraph: the roadmap lists the development stages in relay order.
Owners and teammates' agents update the Status, Started and Finished fields
and tick exit criteria. Stage definitions and exit criteria change only by a
decision record, which is linked from the stage.

Then a summary table with columns Stage, Name, Owner, Status, Started,
Finished. Status values: `not started`, `in progress`, `done`. Stage 0 is
`in progress` with Started 2026-11-12. All other stages are `not started`
with empty dates.

Then one section per stage with owner, scope (from the proposal, in
`01-project-context.md`), and exit criteria as a checklist:

- **Stage 0, Repository setup (Pranav Dhinakar).** Exit criteria: skeleton
  matches `docs/setup/02-repo-spec.md`; CI passes on `main`; teammates added
  as collaborators; first devlog entry and decision record merged.
- **Stage 1, Data, profile, pipeline, V1 and V2 (Lashana Narayan).** Exit
  criteria: organization profile final; sources collected and listed in
  `data/manifest.csv` with a dev/eval split; labeling guide written and
  frozen; evaluation labels set by two labelers and frozen; JSON schema
  defined; API pipeline produces signals for the dev set with V1 and V2;
  handoff note written.
- **Stage 2, V3, verifier, evaluation (Deepika Shrestha).** Exit criteria:
  V3 prompt; quote verifier with tests; evaluation harness; full evaluation
  runs committed in `eval/runs/`; results table generated from committed
  runs; weekly-brief output; handoff note written.
- **Stage 3, Consolidation and end-to-end testing (Pranav Dhinakar).** Exit
  criteria: one coherent application with a demo interface; end-to-end
  use-case tests; README complete; project documentation, prompt and testing
  appendix, and AI use and ethics reflection written in `docs/`.
- **Stage 4, Presentation and submission (all).** Exit criteria: recorded
  presentation with demo; repository shared with the instructor; peer
  evaluations submitted.

End with a line saying stage end dates are set by the team and recorded
here when agreed. Do not invent dates.

## docs/devlog/

One file per working session, named `YYYY-MM-DD-<firstname>-<topic>.md`,
for example `2026-11-14-lashana-source-manifest.md`. One file per session
means teammates never edit the same log file. Entries are append-only.

### docs/devlog/_TEMPLATE.md

```
# <date> <author>: <short title>

- Author:
- Roadmap stage:
- AI tools and models used: (tool name and model, or "none")
- Pull request or commit:

## What changed and why

## Files touched

## How it was verified
(commands run and their result, tests, manual review)

## AI contribution and human review
(what the AI drafted or suggested; what the author accepted, changed or
rejected, and why)

## Open issues
```

### First entry: docs/devlog/2026-11-12-pranav-repo-setup.md

The setup agent writes this entry about its own session using the template.
Author: Pranav Dhinakar. Stage: 0. Tools: Claude Code with the exact model
the session reports. "What changed" summarizes the skeleton. "How it was
verified" records the real output of the verification steps in
`04-rules-and-acceptance.md`. "AI contribution and human review" states that
the setup brief in `docs/setup/` was drafted with Claude and reviewed by
Pranav, that the skeleton was generated by the setup agent from that brief,
and leaves one line marked `To be completed by Pranav after review:` for him
to fill in. Pull request or commit: `initial commit (to be filled in)`.

## docs/decisions/

Numbered records, `NNNN-short-title.md`, never renumbered. A superseded
record stays and gets a line pointing to the record that replaces it.

### docs/decisions/_TEMPLATE.md

```
# NNNN <title>

- Date:
- Status: proposed | accepted | superseded by NNNN
- Decided by:

## Context

## Options considered

## Decision

## Consequences
```

### First record: docs/decisions/0001-relay-structure.md

Date 2026-11-12. Status accepted. Decided by Pranav Dhinakar, keeping the
structure in the team proposal. Context: the proposal assigns work in a
relay (Lashana weeks 1 and 2, Deepika weeks 3 and 4, Pranav week 5).
Options considered: the relay as proposed; parallel workstreams with all
three members active from week 1. Decision: keep the relay. Each stage owner
has creative control of their stage; the skeleton stays minimal so it does
not constrain them; Pranav consolidates the stages into one application in
stage 3 with end-to-end testing. Consequences: handoff notes and devlog
entries carry the context between stages; stage 3 includes integration time.

## docs/handoff/

### docs/handoff/_TEMPLATE.md

```
# Handoff: stage <n>, <owner>

- Date:
- Stage:
- Next owner:

## What I built

## How to run it

## Decisions I made and why
(link decision records)

## Known issues and limitations

## What the next stage needs to know
```

`lashana.md` and `deepika.md` are copies of the template with the stage
number and owner filled in and every section empty, so each owner has a file
ready.

## .github/pull_request_template.md

```
## Summary

## Roadmap stage

## Devlog entry
docs/devlog/

## AI tools used
(tool and model, or "none")

## How this was verified

## Checklist
- [ ] Devlog entry added (or the PR has the no-devlog label)
- [ ] No keys, .env or private data
- [ ] No sealed evaluation material was used to write prompts, profiles or definitions
- [ ] ruff and pytest pass
```

## CI workflows

### .github/workflows/ci.yml

Runs on `push` to `main` and on `pull_request`. Ubuntu, Python 3.12,
`pip install -e ".[dev]"`, then `ruff check .` and `python -m pytest`. No
secrets and no network calls beyond package installation.

### .github/workflows/devlog-check.yml

Runs on `pull_request` with types `opened`, `synchronize`, `reopened`,
`labeled`, `unlabeled`. Skips when the PR has the label `no-devlog`.
Otherwise checks out with full history and fails unless the PR adds at least
one file matching `docs/devlog/YYYY-MM-DD-*.md` (a date-prefixed name, so
the template does not count), comparing against the base branch. The failure
message tells the author to add a devlog entry or apply `no-devlog` for
trivial or docs-only changes.

The `no-devlog` label must exist in the GitHub repository; the final report
gives Pranav the command to create it.
