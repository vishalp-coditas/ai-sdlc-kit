# Project profile

| Field | Value |
|---|---|
| Project | **<name>**: <one-line description> |
| Domain / region | <domain, country/region, data-residency needs> |
| Current phase | <phase>, see `docs/02-requirements/` |
| Stack | Not decided yet (stage 04) |
| Repo | `<owner>/<repo>` (docs, `.claude/` kit, `conversations/`, code in `codebase/`) |
| Tracking | GitHub Issues + Project board `<n>` (`python .claude/tools/plan.py sync --project <n>`) |
| Team | <solo / team> + Claude Code |
| Confidentiality | <what must stay private> |

# How we work

This project uses the **AI-SDLC kit** (`.claude/`, version in `.claude/kit.lock`). The playbook `.claude/process/playbook.md` defines the stages, gates, workflows and quality standards. Stage state is in `docs/sdlc-state.json`.

- Start with `/sdlc`. End every session with `/session-wrap`.
- **Don't edit kit files here.** Change them in the kit repo, then run `python .claude/tools/kit.py update --from <kit>`. Project-only rules go in `.claude/rules/project/`.
- Source of truth: decision record (questionnaire) → RD → plan → architecture → contract → test spec → code.
- Everything traces to requirement IDs. Decisions change only through the Decision log.
