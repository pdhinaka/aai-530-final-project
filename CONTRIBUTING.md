# Contributing

## Branches

Work on short-lived branches named `<firstname>/<topic>`, for example
`lashana/sources-manifest`. `main` must always pass CI.

## Pull requests

Every change reaches `main` through a pull request reviewed by one other
teammate. Fill in the pull request template completely.

## Commits

Write plain descriptive commit messages. Commits are authored by the human
teammate. Do not add AI co-author trailers, session links or "generated
with" lines.

## Secrets

Never commit `.env` or any key. If a key is committed by mistake, rotate it
immediately and tell the team.

## Test-set sealing

Documents and labels under `data/eval/` and the evaluation label files are
sealed. Nothing that shapes model behavior may be written or revised while
looking at sealed items. That includes prompts, category or relevance
definitions, organization profiles, few-shot examples and schema
descriptions. Iterate on `data/dev/` only.

The order is fixed:

1. Write the labeling guide before labeling.
2. Label the evaluation set once.
3. Freeze the labels before any model output on the evaluation set exists.

Never revise a prompt after seeing evaluation results. Make the change on
the dev set and record it as a new prompt version in `prompts/CHANGELOG.md`.

## Logging

Every working session that changes the repository adds a devlog entry, as
defined in `AGENTS.md`.

## Style

Python 3.12, PEP 8 at 79 characters, enforced by ruff.
