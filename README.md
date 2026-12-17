# AI-SDLC kit

A reusable process kit for building an application end to end with **Claude Code**, following a gated SDLC:
discovery → requirements → planning → architecture → UX / API contract / test spec → build → verify → release → operate.

The process is enforced by hooks rather than by memory. Every stage has an exit document and an approval gate, tests are specified before code, and everything traces back to requirement IDs.

The full process is in **[.claude/process/playbook.md](.claude/process/playbook.md)**.

## What's inside

```
.claude/
├── process/playbook.md     # the process: stages, gates, workflows, quality standards, decisions
├── skills/                 # /sdlc (router), /session-wrap, /discovery, /requirements, /planning,
│                           # /architecture, /design (ux, contract, test-spec), /build, /verify, /qa, /release, /ops
├── rules/                  # docs, git, traceability, security-privacy, testing, api-contract, ui
├── agents/                 # trace-checker, doc-reviewer, ui-reviewer (read-only)
├── hooks/sdlc.py           # stage state CLI + hooks: session context, stage gate, git/secret guard,
│                           # doc versions, no weakened tests, frozen specs, format/lint, conversation export
├── tools/                  # kit.py (install/update), plan.py (plan check + GitHub issue sync),
│                           # export_conversation.py
├── templates/              # scaffolding for a new project (CLAUDE.md, sdlc-state.json, docs index, ...)
└── settings.json           # hook wiring
.github/pull_request_template.md
.gitattributes
```

**Conventions the kit assumes in a project:**
- `docs/<nn>-<stage>/` for stage documents, plus `docs/sdlc-state.json` for stage state.
- `codebase/` for the application monorepo.
- `conversations/` for exported sessions.
- GitHub Issues + a Project board for tracking.

**Requirements:** Python 3.10+, git, the GitHub CLI (`gh`, with the `project` scope for boards), and Claude Code.

## Start a new project

```powershell
git clone https://github.com/vishalp-coditas/ai-sdlc-kit.git
```
```powershell
mkdir my-app; cd my-app; git init -b main
```
```powershell
python ../ai-sdlc-kit/.claude/tools/kit.py install --from ../ai-sdlc-kit --to .
```

Then:
1. Fill in the `CLAUDE.md` profile and set `"project"` in `docs/sdlc-state.json`.
2. Open Claude Code and run `/sdlc`. Stage 00 is approved by merging the setup PR, then `/discovery` starts.

## Update a project to the latest kit

```powershell
python .claude/tools/kit.py update --from https://github.com/vishalp-coditas/ai-sdlc-kit.git
```

- Kit-owned files are overwritten, and files the kit dropped are removed.
- Project files are never touched: `docs/`, `codebase/`, `CLAUDE.md`, and project-only rules in `.claude/rules/project/`.
- `.claude/kit.lock` records the installed version.

## Changing the kit

1. Edit **here**, never in a project's copy.
2. Run the self-tests: `python .claude/hooks/sdlc.py selftest` and `python .claude/tools/kit.py selftest`.
3. Add a version row to the playbook. Tag a release (`vX.Y.Z`).
4. Run `kit.py update` in each project.

Improvements usually come from the `/ops retro` prompt-pattern review in a project.

## Used by
- `vishalp-coditas/dabba`
