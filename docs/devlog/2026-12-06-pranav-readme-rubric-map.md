# 2026-12-06 Pranav Dhinakar: README rubric map

- Author: Pranav Dhinakar
- Roadmap stage: 4
- AI tools and models used: Claude Code with Claude Opus 5.5
  (`claude-opus-5-5`)
- Pull request or commit: branch `pranav/readme-rubric-map`
- Reviewed by: pending (Pranav)

## What changed and why

`README.md` is reorganized so the instructor can find the evidence for
each part of the assignment. A new "Where to find each part of the
assignment" table maps every deliverable and requirement to the files and
documentation sections that answer it, with clickable links and section
anchors into `docs/PROJECT_DOCUMENTATION.md` and `docs/APPENDIX.md`. The
team presentation recording row reads "link to be added".

The order is now: intro with a line of links, demo GIF, the rubric map,
Try the app (hosted, Codespaces, local, offline notes, screenshots in a
collapsed block, reproduce commands), How it works with Models, Results in
brief, Repository structure, Setup, Environment variables, Running new
model calls, Running checks, Known limitations, and Team and how we work.
Paths in How it works and Repository structure are links.

Removed: the Status section (`docs/ROADMAP.md` holds stage status and is
linked), the Demo app section (its pointer to `app/README.md` is in Try the
app), the old "To see / Open" table (replaced by the rubric map), and the
last Known limitations bullet about press release storage. No numbers
were added; every number kept was already in the README.

## Files touched

`README.md`, this entry.

## How it was verified

A script extracted every relative link and image path in `README.md`,
checked each against `git ls-files` (files and their parent directories),
and checked each `#anchor` against the headings of its target file by the
GitHub slug rule: 83 relative links, 18 with anchors, 0 failures. The
`<details>` block has blank lines around the screenshot table.
`.venv/bin/ruff check .`: all checks passed. `.venv/bin/python -m pytest
-q`: 45 passed.

## AI contribution and human review

The AI restructured the README and drafted this entry. Existing sentences
were moved, not rewritten. Pranav reviews the rubric map wording and adds
the team presentation recording link when it exists.

## Open issues

Team presentation recording link to be added to the rubric map.
