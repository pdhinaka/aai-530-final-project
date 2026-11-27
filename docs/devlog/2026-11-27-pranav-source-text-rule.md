# 2026-11-27 Pranav Dhinakar: Source text storage rule

- Author: Pranav Dhinakar
- Roadmap stage: 0 (rule change made for stage 1 data)
- AI tools and models used: Claude Code with Claude Opus 5.5
  (`claude-opus-5-5`)
- Pull request or commit: commit "Allow full-text sources while the repo
  is private" on `main`

## What changed and why

Replaced the source-document storage rule in `data/README.md`. The stage
0 rule allowed full text only for federal government documents. Lashana
Narayan's 15 stage 1 sources were run through the pipeline as full text,
so the old rule would leave those runs impossible to reproduce from the
repository. The new rule allows full text for any document while the
repository is private, requires the `url`, `retrieved` and `license`
fields in `manifest.csv`, defines three license values
(`public-domain-us-gov`, `state-gov`, `copyrighted`), and requires
non-public-domain text to be replaced by a URL plus excerpt before the
repository is made public. Decision record 0002 records the options and
the choice.

## Files touched

- `data/README.md` (rewritten)
- `docs/decisions/0002-source-text-storage.md` (new)
- `docs/devlog/2026-11-27-pranav-source-text-rule.md` (new)

`docs/setup/02-repo-spec.md` still contains the old `data/README.md`
description. It was not edited, because `docs/setup/` is read only;
decision 0002 states that it supersedes that line.

## How it was verified

1. `git status` on `main` before any change: up to date with
   `origin/main`, working tree clean.
2. `git fetch origin` and `git pull --no-rebase origin main`: `Already up
   to date.` `git log --oneline -5` showed one commit, `455bbc5 Initial
   repository skeleton and audit framework`.
3. `conda run -n aai530 python -m pytest`: 1 item collected,
   `tests/test_smoke.py .`, `1 passed in 0.01s`.
4. `conda run -n aai530 python -m ruff check .`: `All checks passed!`
5. `git diff` of the three files reviewed before commit.

## AI contribution and human review

Pranav Dhinakar wrote the new `data/README.md` text and specified the
context, options, decision and consequences for decision 0002. Claude Code
wrote the README text as given, drafted decision 0002 and this entry from
that specification, and ran the commands above. No model API calls were
made.

Reviewer's notes:

## Open issues

- The stage 1 source files and manifest rows are not yet on `main`; the
  pull on 2026-11-27 found no new commits.
- A cleanup step must be done before the repository is made public.
