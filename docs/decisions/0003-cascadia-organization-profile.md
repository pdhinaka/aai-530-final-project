# 0003 Cascadia organization profile replaces the Corvane placeholder

- Date: 2026-11-22
- Status: accepted
- Decided by: Lashana Narayan (stage 1 owner)

## Context

The skeleton shipped `configs/corvane/profile.md` as a placeholder for the
stage 1 owner to replace or revise. The organization profile drives the
relevance judgment in prompts V2 and V3 and is the reference for human
labeling, so it had to be final before evaluation labeling.

## Options considered

1. Revise the Corvane placeholder.
2. Profile a real company.
3. Write a new fictional company with real, public competitors.

## Decision

Option 3: Cascadia Clinical Decisions (fictional), a clinical decision
support and utilization management vendor whose fastest-growing segment is
California Medi-Cal behavioral health. It has four products (Cascadia
Criteria, Auth, BH and Insights), five strategic priorities, a relevance
scale and the category tie-break rule. A fictional company lets the team
discuss strategy freely; real competitors (InterQual, MCG, eviCore,
Carelon, Cohere Health, Availity, Netsmart, Qualifacts) keep the signals
realistic. The behavioral health segment gives California regulatory
documents a clear connection to the company.

The profile is in `configs/cascadia/profile.md`. The output schema, whose
`affected_products` values are Cascadia's products, is company-specific
and sits beside it in `configs/cascadia/signal_schema.json`. The
`configs/corvane/` placeholder was removed.

## Consequences

The profile was frozen before evaluation labeling. Any change to it now
requires a new prompt version and invalidates comparisons with earlier
runs.
