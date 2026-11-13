# 04 Rules and acceptance

## Hard rules for the setup session

1. Do not run any git command that changes state: no `add`, `commit`,
   `reset`, `checkout`, `stash`, `branch`, `tag`, `push`, `remote`, `config`
   changes. Read-only git is allowed and must be run as
   `git --no-optional-locks <command>`. Pranav commits and pushes.
2. Do not create GitHub repositories, labels, collaborators, branch rules or
   anything else on GitHub. Give Pranav the commands instead.
3. Do not delete or move any existing file. Do not modify anything under
   `docs/setup/`. Do not write outside this repository folder.
4. Never print, log or echo the value of any API key. Do not create `.env`.
   Make no model API calls.
5. No AI authorship anywhere: no co-author trailers, session links,
   "generated with" lines or tool credits in any file. The devlog entry may
   name the tool and model as a factual record of what was used, as
   `03-audit-protocol.md` requires.
6. Install Python packages only into `.venv/` inside this repository. Do not
   install anything globally and do not modify conda environments. Do not
   download models.
7. Build only what `02-repo-spec.md` and `03-audit-protocol.md` specify. No
   schema, model client, prompts, verifier, evaluation code, app code or
   sample data. Those belong to the stage owners.
8. No invented facts: no dates beyond those given, no GitHub handles, no
   results. Use the placeholders the spec names.
9. Ask before building: list every question whose answer would change what
   you build, in one batch, and wait. If there are none, say so and proceed.

## Writing style for files you create

Direct, declarative, plain. No emoji, no em-dashes, no marketing language,
no filler. Prose for explanations; lists and tables where they are clearer.
Wrap Markdown and Python at 79 characters where practical.

## Verification steps

Run these from the repository root after building, and record the real
output in the first devlog entry.

1. Create the environment and install:
   `conda run -n aai530 python -m venv .venv`, then
   `.venv/bin/python -m pip install -e ".[dev]"`. If the `aai530` conda env
   is unavailable, use any Python 3.12 and say which.
2. `.venv/bin/python -m ruff check .` passes.
3. `.venv/bin/python -m pytest` passes.
4. Both workflow files parse as YAML. If `actionlint` is installed, run it;
   otherwise parse them with Python and say that `actionlint` was not run.
5. Every file in the target tree in `02-repo-spec.md` exists, and nothing
   else was added apart from `.venv/` and tool caches that `.gitignore`
   covers. Show `git --no-optional-locks status --short --untracked-files=all`
   output.
6. Search all created files for attribution lines
   (`Co-Authored-By`, `Generated with`, `claude.ai/code`) and for the
   characters of an em-dash, and report zero matches outside `docs/setup/`.
   The devlog entry's factual tool line is the only allowed mention of the
   tool.
7. Confirm `.env` does not exist and `.env.example` contains no value.

## Acceptance checklist

- [ ] Target tree complete and nothing extra
- [ ] README, CONTRIBUTING, AGENTS.md, CLAUDE.md match their specs
- [ ] ROADMAP has five stages, stage 0 in progress, no invented dates
- [ ] First devlog entry and decision record 0001 written; templates present
- [ ] Handoff files for Lashana and Deepika present and empty
- [ ] PR template and both workflows present
- [ ] Corvane placeholder profile written with its placeholder line
- [ ] ruff and pytest pass in `.venv`
- [ ] No attribution lines, no keys, no `.env`
- [ ] `docs/setup/` unchanged

## Final report to Pranav

End the session with a short report:

1. The acceptance checklist with each item marked pass or fail.
2. The verification output, trimmed to the relevant lines.
3. Anything you could not do, any judgment call you made, and any conflict
   you found between this brief and the team proposal.
4. The commands below for Pranav to run himself after reviewing the files,
   exactly as written, with no comments inside the code block:

```
cd /Users/pranavdhinakar/Documents/LLM-Engineering/aai-530-final-project
git status
git add .
git commit -m "Initial repository skeleton and audit framework"
git push -u origin main
gh label create no-devlog --repo pdhinaka/aai-530-final-project --description "PR needs no devlog entry" --color cccccc
```

5. The commands to add collaborators once the GitHub usernames are known:

```
gh api -X PUT repos/pdhinaka/aai-530-final-project/collaborators/LASHANA_GITHUB_USERNAME -f permission=push
gh api -X PUT repos/pdhinaka/aai-530-final-project/collaborators/DEEPIKA_GITHUB_USERNAME -f permission=push
```

6. A reminder to replace the placeholder handles in `CODEOWNERS` and to fill
   in the line marked for him in the first devlog entry.
