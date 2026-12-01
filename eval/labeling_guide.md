# Labeling guide

Labelers assign one category and one relevance level to each evaluation
document, from the definitions in `configs/cascadia/profile.md`, sections
"Relevance scale" and "Signal categories". This guide restates those
definitions and the procedure. It adds no new rules.

This file was written on 2026-11-25. The first set of labels
(`labels.csv`, 2026-11-22) was made against the same profile definitions,
which were written earlier the same day, before this file existed.

## Category: who acted

| Category | Who acted |
| --- | --- |
| Regulatory/policy | A government body or a government-commissioned reviewer |
| Payer/UM | A health plan, payer or payer trade group |
| Market/technology | Anyone else |

Tie-break: classify by who acted. A government body acting means
Regulatory/policy, even if the topic is AI. A payer acting means Payer/UM.
Everything else is Market/technology.

## Relevance to Cascadia

| Level | Definition |
| --- | --- |
| High | Directly affects a Cascadia product, a core customer obligation or a named competitor; likely requires action or a product or roadmap decision within 12 months. |
| Medium | Affects the market or customers indirectly, or is an early-stage development (proposed rule, pilot, announcement without details) worth monitoring. |
| Low | Interesting healthcare news with no clear connection to Cascadia's products, customers or competitors. |

## Procedure

1. Label from the document text in `data/eval/` and the profile only. Do
   not look at model output or at another labeler's file.
2. Fill in `category_label`, `relevance_label` and `notes` in your own
   file: `labels.csv` (Lashana Narayan) or `labels_deepika.csv`
   (Deepika Shrestha). Write `UNSURE` in the notes when a call is close.
3. Compare the two files and discuss disagreements. Record the agreed
   labels in `labels_final.csv`, the answer key used for scoring
   (`signals.data.load_labels`).
4. Freeze `labels_final.csv` before any model output exists for the
   evaluation split.

Reconciliation was completed on 2026-11-27. The labelers agreed on 6 of 11
documents; of the 5 disagreements, MKT03 relevance changed to High and the
other 4 kept Lashana Narayan's labels. Each changed or disputed row has a
"Reconciled" note in `labels_final.csv`, which is now frozen.

## Independent versus post-discussion labels

`labels_deepika.csv` in this repository holds Deepika Shrestha's
independent labels, made before the labelers discussed them. Deepika's
evaluation notebook and summary report use a later copy of her labels,
revised after that discussion: MKT04, PAY03 and PAY04 relevance changed
from High to Medium. The agreement figures in her report are therefore
post-discussion agreement, not independent agreement.

| Comparison with `labels.csv` | Category | Relevance |
| --- | --- | --- |
| Independent (`labels_deepika.csv`, this repository) | 10/11, kappa 0.86 | 7/11, kappa 0.45 |
| Post-discussion (Deepika's evaluation notebook) | 10/11, kappa 0.86 | 10/11, kappa 0.86 |

Report the independent figures as inter-labeler agreement. Kappa values
were computed with Cohen's formula over the 11 evaluation documents.

Open: the final MKT03 relevance differs. `labels_final.csv` in this
repository has High; Deepika's evaluation used Medium. The team must
settle it and re-score the evaluation runs against the agreed label.
