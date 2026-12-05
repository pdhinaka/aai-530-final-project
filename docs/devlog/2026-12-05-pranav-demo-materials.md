# 2026-12-05 Pranav Dhinakar: Demo materials in the README

- Author: Pranav Dhinakar
- Roadmap stage: 3
- AI tools and models used: Claude Code with Claude Sonnet 5.5
  (`claude-sonnet-5-5`)
- Pull request or commit: commit "Add demo screenshots, GIF and video link
  to the README" on `pranav/stage3-app`
- Reviewed by: Pranav Dhinakar, 2026-12-05

## What changed and why

The README now shows the app before anyone runs it: a 13 second GIF, four
screenshots and a link to the full demo video on a GitHub Release
(`demo-video`, created by Pranav after the push).

## How they were made

Screenshots: the app ran offline with no Databricks variables and no
`.env` in reach, on `localhost`, driven by Playwright at a 1440 px wide
viewport. They show MKT01 (signal), REG01 (not_found quote and held notice),
Compare for MKT01 and the default dev-cache Brief. Only dev documents
appear; I viewed each image and none shows sealed evaluation text.

GIF: two cuts of `cascadia-demo-short.mp4` (the MKT01 run click through
the result, then the schema and quote checks), 960 px wide, 9 fps, ffmpeg
palettegen and paletteuse. No captions were added; the ones visible are
burned into the recording. The recording itself was not re-made and no
model calls were made.

## What I verified

Images are under 600 KB each and the GIF is under 5 MB; ruff check passes and
`python -m pytest -q` passes (45 tests).
