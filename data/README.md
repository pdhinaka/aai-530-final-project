# data

Every document is listed in `manifest.csv`. `dev/` holds documents for
prompt iteration; `eval/` holds the sealed evaluation set. Stage 1 (Lashana
Narayan) collects the sources and sets the split.

While the repository is private (team and instructor only), any document
may be stored as full text. Its row in `manifest.csv` must record the
`url`, the `retrieved` date and one of these `license` values:

- `public-domain-us-gov`: works of federal agencies such as CMS, ONC, FDA
  and MedPAC.
- `state-gov`: state government documents such as California DHCS. These
  are not automatically public domain.
- `copyrighted`: documents from payers, vendors and publications.

Before the repository is made public, every file whose license is not
`public-domain-us-gov` is replaced by its URL plus a short excerpt, unless
its terms have been checked and allow redistribution. See
`docs/decisions/0002-source-text-storage.md`.
