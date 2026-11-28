# 0005 Three categories and a 15-document dataset

- Date: 2026-11-22
- Status: accepted
- Decided by: Lashana Narayan (stage 1 owner)

## Context

The proposal planned five categories (regulatory/policy, payer/UM,
competitive, technology/AI, clinical/healthcare trends) and 30 to 40
documents. With a December 7 deadline and a five-week relay, that was more
than the team could label twice and evaluate carefully. Several of the
five categories overlapped, which would make human agreement low.

## Options considered

1. Five categories, 30 to 40 documents, as proposed.
2. Five categories, fewer documents.
3. Three categories assigned by who acted, 15 documents.

## Decision

Option 3.

- Categories: Regulatory/policy (a government body or
  government-commissioned reviewer acted), Payer/UM (a health plan, payer
  or payer trade group acted) and Market/technology (anyone else). The
  tie-break is who acted, not the topic.
- Relevance: High, Medium or Low, defined in
  `configs/cascadia/profile.md`.
- Dataset: 15 real, public documents, listed in `data/manifest.csv`. The
  dev split has 4 (one per category plus one low-relevance decoy) and is
  used for prompt iteration. The eval split has 11 (three per category plus
  two decoys) and is sealed.

## Consequences

With 11 evaluation cases, results are reported as counts with a
per-document table, and small differences are not treated as meaningful.
The small sample is a stated limitation.
