# Repository setup brief

These documents are the instructions for the coding agent that builds the
initial skeleton of this repository. They are inputs, written on 2026-11-12
and reviewed by Pranav Dhinakar before the setup session. The setup agent
reads them and must not edit them. They stay in the repository as the first
entry in the project's audit trail.

## Read order

| File | Purpose |
| --- | --- |
| `01-project-context.md` | What the project is, who is on the team, the relay timeline, the grading rubric |
| `02-repo-spec.md` | Every file and folder to create, and what each must contain |
| `03-audit-protocol.md` | Agent instructions, roadmap, devlog, decision records, handoff notes, PR template, devlog CI check |
| `04-rules-and-acceptance.md` | Hard rules, what is out of scope, verification steps, acceptance checklist, final report |
| `reference/team-proposal-2026-11-12.txt` | The team proposal as received from Lashana Narayan, unedited |

If these documents conflict, `04-rules-and-acceptance.md` wins, then
`02-repo-spec.md`, then the others. If a document conflicts with the team
proposal on scope or ownership, the proposal wins and the agent reports the
conflict instead of resolving it.

## Kickoff prompt

Pranav starts the setup session from the repository root with this prompt:

```
Read every file in docs/setup/ in the order its README gives, including the team proposal in docs/setup/reference/. Then build the repository skeleton exactly as docs/setup/02-repo-spec.md and docs/setup/03-audit-protocol.md describe, follow every rule in docs/setup/04-rules-and-acceptance.md, run its verification steps, and finish with the final report it specifies. Do not run any git command that changes state. Before writing any file, list any question whose answer would change what you build and wait for my answers.
```

## Session context

The parent folder `LLM-Engineering/` has its own `.claude/CLAUDE.md` with
Pranav's course rules. Claude Code loads it automatically when started inside
this repository. Those rules still apply. This brief adds project-specific
instructions on top of them.
