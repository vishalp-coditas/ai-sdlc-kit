---
name: planning
description: Stage 03. Turns the approved RD into a delivery plan with milestones, epics, stories (with requirement IDs, acceptance criteria, estimates, dependencies) and a traceability matrix. Use for "/planning", "plan the phases", "break this into stories".
---
# /planning: stage 03

**Output:** `docs/03-planning/`
- `plan.md`: milestones and epics.
- `stories/` or a stories table inside `plan.md`; keep it in one file until it grows past ~60 stories.
- `traceability.md`: requirement → story → TC → test → PR, filled in as work proceeds.

## Steps
1. **Milestones:** vertical slices that each end in something demoable and releasable. M1 is the thinnest end-to-end path through the core loop. Each milestone has a goal, an exit demo and its requirement IDs.
2. **Epics per milestone**, then **stories**. Each story has:
   - `S-nn`, title, requirement IDs, acceptance criteria (copied by reference, not rewritten)
   - type (BE / FE / full-stack / infra / test)
   - estimate (S/M/L, with L to be split)
   - dependencies
   - which test-matrix rows apply (playbook §5.3)
3. **Order:** dependencies first, risky items early (the risks list from discovery), and per milestone the infra/CI story comes first.
4. **Coverage check:**
   - Run `python .claude/tools/plan.py check`: ID coverage, unknown IDs, dependency cycles, estimates in both sizings. It also regenerates `traceability.md`.
   - Then run the `trace-checker` agent for semantic fit.
   - Every `FR`, `BR` and `NFR` maps to a story, or is explicitly deferred to a backlog section.
5. **Cross-cutting stories:** auth, roles, audit log, i18n, observability, CI, seed data, security scans, load test setup. Make them explicit so they aren't forgotten.
6. **DevOps track:**
   - CI/CD + environments in milestone 1; backups before real money; production readiness + security gate before the first real users.
   - **External lead-time items** (payment KYC, messaging approvals, regulatory registrations, app stores, domains) as a week-1 story.
7. **Open questions** go to the user with defaults, as in the questionnaire pattern.
8. **Publish:** `python .claude/tools/plan.py sync --dry-run`, then `sync` (add `--project <n>` once a Project board exists). This creates or updates one GitHub issue per story.

## Done when
Every requirement is mapped, no story is larger than L, dependencies are acyclic, milestones have exit demos, and the user has agreed the M1 scope. Then `/sdlc review 03`.
