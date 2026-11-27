# 0002 Source text storage

- Date: 2026-11-27
- Status: accepted
- Decided by: Pranav Dhinakar

## Context

The stage 0 rule in `data/README.md` allowed full text only for federal
government documents. Documents from payers, vendors and publications were
to be stored as a URL plus a short excerpt. Lashana Narayan's 15 stage 1
sources were run through the pipeline as full text, so storing a URL plus
an excerpt would make the logged runs impossible to reproduce from the
repository.

## Options considered

1. Store full text for all documents while the repository is private,
   record each document's license in `manifest.csv`, and remove
   non-public-domain text before the repository goes public.
2. Keep the rule and commit only the URL, an excerpt and a SHA-256 hash of
   the text used.
3. Keep the rule unchanged.

## Decision

Option 1.

## Consequences

All 15 documents can be committed as full text. The `license` column in
`manifest.csv` is required for every row. A cleanup step is needed before
the repository goes public. The `data/README.md` line in
`docs/setup/02-repo-spec.md` is superseded by this decision.
