# 2026-12-05 Pranav Dhinakar: README entry points and status

- Author: Pranav Dhinakar
- Roadmap stage: 3 and 4
- AI tools and models used: Claude Code with Claude Sonnet 5.5
  (`claude-sonnet-5-5`)
- Pull request or commit: branch `pranav/readme-entry-points`
- Reviewed by: pending (Pranav)

## What changed and why

The "Review this project" section of `README.md` now opens with the three
ways to try the app: the hosted copy, GitHub Codespaces and a local run.
The Status section matches `main`: stage 3 is merged (pull requests #4, #5
and #6), stage 2's handoff note is still empty, stage 0 is unchanged and
stage 4 is in progress. The stale references to `pranav/stage3-app` and to
missing screenshots and video link are gone.

`docs/ROADMAP.md` marks stage 3 done and stage 4 in progress, and ticks the
README criterion. Evidence: `docs/screenshots/` (four PNGs and `demo.gif`),
the video link in `README.md`, `app/requirements.txt`,
`.devcontainer/devcontainer.json`. A new stage 3 criterion records the
hosted copy and Codespaces paths. The documentation criterion no longer
mentions `confirm: Pranav` markers, since none remain in
`docs/PROJECT_DOCUMENTATION.md` or `docs/APPENDIX.md`. Stage 4 items are not
ticked. `app/README.md` lists the hosted copy URL.

## Files touched

`README.md`, `docs/ROADMAP.md`, `app/README.md`, this entry.

## How it was verified

`docs/handoff/deepika.md` read and still the empty template. `git log main`
shows the merges of pull requests #4, #5 and #6. Relative links and images
in `README.md` and `app/README.md` checked to resolve. `ruff check .` and
`python -m pytest -q` results: ruff clean, 45 tests passed.
The hosted copy URL was not opened in this session; VERIFY that it loads.

## AI contribution and human review

The AI drafted all text. Pranav reviews the wording and confirms the hosted
copy is live. The "private or public" question for the hosted copy is left
unstated on purpose.

## Open issues

Stage 0 skeleton check and Deepika's handoff note remain open.
