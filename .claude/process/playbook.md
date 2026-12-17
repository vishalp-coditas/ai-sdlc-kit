# AI-Driven SDLC Playbook

| Version | Date | Change |
|---|---|---|
| 0.1 | 2026-12-17 | First draft (project-specific) |
| 0.5 | 2026-12-18 | **Kit separated** into its own repo; everything generic lives under `.claude/` (playbook in `.claude/process/`, scripts in `.claude/tools/`, templates in `.claude/templates/`), installed/updated by `kit.py` (P14). Application code lives in `codebase/` (P15). H6 configured by `on_code_edit` in the stage file |
| 0.4 | 2026-12-17 | Adopt an open-source design system (P12). DevOps track from the first milestone + external lead-time items (§10). GitHub Issues + Project for execution tracking, plan.md as the scope baseline, `.claude/tools/plan.py` (P13, replaces P5) |
| 0.3 | 2026-12-17 | `.claude/` built: H2 gates on the owning stage being *not started* (`set` checks prerequisites); state changes only through `.claude/hooks/sdlc.py`; `approve` checks that the stage PR is merged. All hooks in one self-tested script |
| 0.2 | 2026-12-17 | Made **generic and reusable**. Added a UX review gate, test specs written before code, contract-first APIs, a per-task test matrix, security and load testing, and extra practices (§10). P1–P5 answered |

**What this is:** a project-agnostic process for building an application end to end with Claude Code. It defines the stages and gates, the workflows, the quality and testing standards, and the skills, rules and hooks that enforce them.
**Reuse:** this playbook is part of the **AI-SDLC kit** (repo `ai-sdlc-kit`): everything under `.claude/` plus the PR template and `.gitattributes`. Project specifics live only in the project's `CLAUDE.md` and `docs/sdlc-state.json`. To start a project: `python .claude/tools/kit.py install --from <kit> --to <project>` (creates the scaffolding from `.claude/templates/`). To pick up kit improvements: `kit.py update`. Kit files are edited **only in the kit repo** (P14).

**Exit criterion for stage 00:** this playbook is approved, the kit is installed (`.claude/kit.lock`), the project profile in `CLAUDE.md` is filled in, and the hook self-test passes.

---

## 1. Principles

1. **Sequence is enforced, not remembered.** Hooks check stage order and gates.
2. **One source of truth per kind of fact.** Decisions are in the decision record (questionnaire), requirements in the requirements doc (RD), interfaces in the contract, expected behaviour in the test spec, and the work itself in code. Other documents link to these and never copy them.
3. **Specify before you build.** UX, API contract and test cases are approved **before** the code that implements them is written.
4. **Tests prove requirements.** Every requirement has test cases. A test is never weakened to make code pass; if the test is wrong, a change request fixes the spec first.
5. **Everything traces.** Requirement ID → test case ID → story → PR → commit.
6. **The human approves, Claude drafts.** You approve each gate and each PR. (Solo setup: you are author-reviewer, and Claude runs the automated review.)
7. **Smallest complete step.** One exit document or one task per session. No speculative scaffolding.
8. **Learn from our own sessions.** Conversations are exported and reviewed each milestone to improve the skills and rules.

---

## 2. Stages and gates

| # | Stage | Exit document(s) | Gate |
|---|---|---|---|
| 00 | Process setup | This playbook + working `.claude/` | Approved + hooks tested |
| 01 | Discovery | Analysis + decision record (questionnaire) with every question answered | Approved |
| 02 | Requirements | RD: business rules, functional and non-functional requirements, acceptance criteria | Approved (+ client sign-off) |
| 03 | Planning | Milestones → epics → stories, each with requirement IDs, dependencies and estimates | Approved |
| 04 | Architecture | Architecture doc, tech stack ADRs, monorepo layout, **threat model**, NFR budgets (performance, availability), stack coding rules | Approved |
| 05a | **UX design** | Project theme on the **adopted open-source design system** + clickable prototype per user flow, built from the library's components | **UX review gate** |
| 05b | **API contract and data model** | OpenAPI (or equivalent) contract, data model, error model, auth model | Approved |
| 05c | **Test specification** | Test cases (TC-IDs) from acceptance criteria, covering functional, auth, validation, security and load scenarios | Approved |
| 06 | Development | Merged PRs, task by task, each passing its tests (§4.2) | Each PR approved + CI green |
| 07 | Verification (per milestone) | Full regression, e2e, visual and accessibility, security scan, load test, UAT checklist → test report | Approved |
| 08 | Release | Environments, CI/CD, migrations, release notes, rollback plan | Approved |
| 09 | Operations and improvement | Monitoring, incident runbooks, feedback backlog, retrospective | Continuous |

- Stages **06 → 07 → 08** repeat for each milestone. 05a/b/c can be done **per milestone**: design only what the next milestone builds.
- Earlier stages are reopened only through a **change request** (§4.4).
- Gate state lives in `docs/sdlc-state.json`, which hooks read; `docs/README.md` mirrors it for people. Status flow: `not_started → in_progress → in_review → approved`. **Merging the stage PR = approval**, and `/sdlc approve` does the bookkeeping. [P1]

---

## 3. Session workflow

```
SessionStart hook → current stage, open items, last session summary
/sdlc            → where we are + next step
stage skill      → draft / build
review loop      → questions with recommended defaults → your answers → recorded
/session-wrap    → update docs + state, commit, push, PR
SessionEnd hook  → conversation exported to conversations/
```

---

## 4. Workflows

### 4.1 Document stages (01–05, 07, 08)
1. Create a branch `stage/<nn>-<name>`.
2. Draft from the stage skill's template.
3. List open questions with a recommended default for each.
4. Record your answers.
5. Bump the version.
6. Run doc-reviewer (§6).
7. Open a PR. Merging it is the gate approval.

### 4.2 Development loop, per task
| Step | What happens | Done when |
|---|---|---|
| 1 Ready | Pick a story that meets the **Definition of Ready** (§5.1). Create a branch `feat/<story-id>-<slug>` | DoR met |
| 2 Tests first | Turn the story's TC-IDs into automated tests. Run them and see them **fail** | Red tests committed |
| 3 Build | Write the smallest code that passes, following the contract and the approved UX | Tests green |
| 4 Verify | Run the test matrix for this change type (§5.3): unit, integration, contract, UI review as needed | All required checks green |
| 5 Review | Run `/code-review` and `/security-review`, check traceability, and check the UI against the prototype if UI changed | No open findings |
| 6 PR | The PR carries story, requirement and TC IDs, test evidence, and screenshots for UI | CI green, you approve, merge |
| 7 Close | Update the story status and the traceability matrix | **Definition of Done** (§5.2) met |

### 4.3 UX → build → UI match
1. **05a:** the design system (tokens + base components) and a clickable prototype per flow. You review it. **The approved prototype screenshots become the reference.**
2. **06:** the app uses the same tokens and components, so it matches the prototype by construction rather than by eye.
3. **After each UI task:**
   - a Playwright e2e test runs the flow;
   - a visual snapshot is taken at defined viewports (mobile and desktop);
   - an accessibility scan runs (axe);
   - Claude compares the screenshot with the prototype reference and lists any differences.
4. **After you approve a screen**, its snapshot becomes the **visual-regression baseline**. From then on, any unintended UI change fails CI.

   Note: comparing the real app pixel-by-pixel against the *prototype* is too brittle (fonts, data, rendering). That's why the prototype is used for human and AI review, and the approved *app* screenshot becomes the automated baseline.

### 4.4 Change requests
1. Add a decision-record entry.
2. Run an impact check across the RD, contract, test spec, stories and code.
3. Update the documents in that order, with version bumps.
4. Update or add tests.
5. Change the code.

Specs and contracts never drift silently from the code.

### 4.5 Bugs
1. Create a branch `fix/<id>`.
2. Write a failing reproduction test.
3. Fix the root cause.
4. Keep the test as a regression test.
5. Open a PR.
6. If the bug happened in production, update the runbook.

---

## 5. Quality standards

### 5.1 Definition of Ready (a story can start)
- It traces to requirement IDs and has acceptance criteria.
- Its UX is approved (if it has UI). The contract covers its endpoints (if it has an API). Its TC-IDs exist in the approved test spec.
- Its dependencies are merged.

### 5.2 Definition of Done (a task is complete)
- All of its TC tests pass, and the earlier tests still pass.
- The required checks in §5.3 are green, and coverage on business-rule code is ≥ 90% (overall ≥ 70%).
- There are no lint or type errors, and no high or critical security findings.
- UI matches the approved UX, the accessibility scan shows no serious issues, and snapshots are approved.
- Docs are updated (traceability, API docs if changed) and the PR is merged.

### 5.3 Test matrix: what runs after each task

| Change type | Unit | Integration (real DB/services) | Contract | E2E (Playwright) | Visual + a11y | Auth / validation / security tests | Load |
|---|---|---|---|---|---|---|---|
| Business logic / rules | ✅ | ✅ if it persists | — | — | — | ✅ if it touches money or permissions | — |
| API endpoint | ✅ | ✅ | ✅ | — | — | ✅ always | if NFR-critical |
| UI screen / flow | ✅ components | — | mocked against contract | ✅ | ✅ | ✅ (role-based visibility, form validation) | — |
| Background job / scheduler | ✅ | ✅ | — | — | — | ✅ if privileged | if NFR-critical |
| Data migration | — | ✅ (up/down on a copy) | — | — | — | — | — |
| Per milestone (stage 07) | full | full | full | full regression | full | **SAST, DAST, dependency + secret scan** | ✅ **load + stress** against NFR targets |

### 5.4 Security testing (standard for every project)
- **Authentication:**
  - login, OTP or password flows, token expiry and refresh, logout and revocation;
  - brute-force and rate limits.
- **Authorisation:**
  - a **negative test for every role × endpoint**: access to another user's data is denied (no IDOR);
  - admin actions are restricted to their roles.
- **Validation:**
  - every input checked against the contract schema;
  - bounds, types, injection payloads, file uploads;
  - error responses that leak no internals.
- **Automated:**
  - SAST (e.g. Semgrep/CodeQL), dependency audit, and secret scan (e.g. gitleaks) on every PR;
  - DAST (e.g. OWASP ZAP baseline) each milestone.
- **Checklist:** OWASP ASVS Level 1 as the minimum, Level 2 for money and PII flows. The threat model from stage 04 drives extra cases.

### 5.5 Load and performance testing
- Load scenarios (e.g. with k6) come from the NFR targets set in stage 04: expected peak users and RPS, p95 latency, error rate.
- Each milestone runs: a **load** test at the expected peak, a **stress** test at 2–3× to find the breaking point, and a **soak** test before release.
- Frontend performance budget (e.g. Lighthouse CI): first load time and bundle size on low-end devices.

### 5.6 Contract-first API
1. The contract (e.g. OpenAPI) is written and approved in 05b, before any FE or BE code.
2. Typed client and server types are **generated** from it. The FE develops against a **mock server** generated from the contract.
3. **Contract tests** in CI check that the BE matches the contract, and schema-based fuzzing (e.g. Schemathesis) finds validation gaps.
4. The test spec (05c) references contract operations, so tests and contract can't disagree.

---

## 6. Skills (`.claude/skills/<name>/SKILL.md`)

| Skill | Stage | Sub-steps |
|---|---|---|
| **sdlc** (router) | all | `status`, `next`, `approve` |
| **session-wrap** | all | state + docs update, commit/push/PR |
| **discovery** | 01 | transcript → analysis → decision record |
| **requirements** | 02 | RD, acceptance criteria, change request + impact check |
| **planning** | 03 | milestones, stories, Definition of Ready, traceability matrix |
| **architecture** | 04 | stack ADRs, threat model, NFR budgets, writes the stack rules and hooks |
| **design** | 05 | `ux` (design system + prototype) · `contract` (API + data model) · `test-spec` (TC-IDs) |
| **build** | 06 | the §4.2 loop for one task: tests first → code → verify → review → PR |
| **verify** | 06/07 | runs the §5.3 matrix for the change type; `ui-review` (snapshot vs prototype) |
| **qa** | 07 | regression, security suite, load suite, UAT, test report |
| **release** | 08 | environments, CI/CD, migrations, release notes, rollback |
| **ops** | 09 | monitoring, incidents, `retro` (includes prompt-pattern review of `conversations/`) |

**Subagents** (`.claude/agents/`, read-only):
- **trace-checker:** finds uncovered requirements, TCs and orphans.
- **doc-reviewer:** checks an exit document against its checklist.
- **ui-reviewer:** compares app screenshots with the prototype.

Code and security review use the built-in `/code-review` and `/security-review`.

---

## 7. Rules (`.claude/rules/*.md`, loaded by path)

| Rule | Applies to | Content |
|---|---|---|
| `docs.md` | `docs/**` | Version tables, ID conventions, source-of-truth order, never rewrite decision history |
| `git.md` | always | Branch names, conventional commits with IDs, no commits to `main`, PR template |
| `traceability.md` | always | Requirement ↔ TC ↔ story ↔ PR links |
| `testing.md` | code + tests | Tests first, the §5.3 matrix, never weaken a test, naming, test data |
| `api-contract.md` | contract + API code | Contract-first, generated types, versioning and breaking-change policy |
| `security-privacy.md` | always | Secrets, PII, authN/authZ patterns, input validation, the §5.4 checklist |
| `ui.md` | FE code | Use design-system tokens and components only, accessibility, test IDs for e2e |
| `<stack>.md` ×N | code | **Written in stage 04** for the chosen stack |

`CLAUDE.md` holds the **project profile** (name, domain, stack, phase, confidentiality) and points to these rules.

---

## 8. Hooks (`.claude/settings.json` + `.claude/hooks/*.py`)

| # | Event | Behaviour |
|---|---|---|
| H1 | SessionStart | Inject the current stage, next step and open items from `sdlc-state.json` |
| H2 | PreToolUse Write/Edit | **Stage gate (hard block)** [P3]: a file under a stage's paths can't be written while that stage is `not_started`, and `sdlc.py set` refuses to start a stage until its prerequisites are approved. `codebase/apps/` and `codebase/packages/` belong to stage 06, which requires 05c. `sdlc-state.json` can't be edited directly |
| H3 | PreToolUse Write/Edit | Raw source evidence (e.g. transcripts) is read-only |
| H4 | PreToolUse Bash | Block push or commit to `main`, force push, and staging secrets or `.env` |
| H5 | PostToolUse docs | Warn when a versioned doc changed without a version row dated today |
| H6 | PostToolUse code | Run the project's `on_code_edit` command from `sdlc-state.json` (format + lint, set in stage 04) on edited `codebase/` files |
| H7 | PostToolUse tests | Block `.only` / `.skip` / commented-out assertions in test files (tests are never silently weakened) |
| H8 | PostToolUse contract | An edit to the API contract or test spec requires a CR ID in the branch name or doc version row; otherwise warn |
| H9 | SessionEnd | Auto-export the conversation to `conversations/` [P4] |

All hooks live in `.claude/hooks/sdlc.py` (`hook <name>`), configured in the stage file `docs/sdlc-state.json`. Run `python .claude/hooks/sdlc.py selftest` after any change to it.

---

## 9. Git, CI and environments

- **Branches:**
  - `main` (always green, approved)
  - `stage/<nn>-<name>`
  - `feat/<story-id>-<slug>`
  - `fix/<id>`
  - `cr/<id>`
- **Commits:** conventional format with IDs, e.g. `feat(FR-C05): …`. **Solo** [P2]: you approve your own PRs after Claude's automated review.
- **Planning:** `plan.md` is the scope baseline; GitHub Issues + Project hold status, comments and backlog [P13].
- **CI pipeline** (from stage 04):
  1. lint + type-check
  2. unit tests
  3. integration tests (real DB in containers)
  4. contract tests
  5. build
  6. e2e + visual + a11y on a preview
  7. SAST, dependency and secret scans

  Load tests and DAST run on demand and per milestone.
- **Environments:** local → dev/preview (per PR, where the stack allows) → staging (UAT, load tests) → production. Infrastructure as code. Seeded test data, never production data in lower environments.
- **Branch protection:** enforced locally by H4. On a free private personal repo GitHub can't enforce it server-side; an org or Pro plan can.

---

## 10. Additional practices (recommended, included)

| Practice | Why | Where |
|---|---|---|
| Definition of Ready / Done | Stops half-specified work starting or half-finished work merging | §5.1–5.2 |
| Threat model (light STRIDE) | Security cases come from real risks, not guesswork | 04 → 05c |
| NFR budgets as numbers | Load and performance tests need pass/fail targets | 04 |
| Accessibility (WCAG 2.1 AA) | Automated axe scan + keyboard checks | §4.3 |
| Migrations: reversible, tested | Prevents data loss on release | §5.3, 08 |
| Observability from the first task | Structured logs, error tracking, health checks, so production issues are visible | 04, 09 |
| Feature flags for risky changes | Ship dark, roll back without a redeploy | 06, 08 |
| Dependency updates (Renovate/Dependabot) + licence check | Supply-chain hygiene | CI |
| Backup and restore drill | A backup that has never been restored is not proven | 08 |
| Semantic versioning + changelog + release notes | Traceable releases | 08 |
| Retrospective per milestone + prompt-pattern review | Improves skills and rules from real sessions | 09 `retro` |
| **DevOps track from the first milestone** | CI/CD, environments, observability in milestone 1; backups before real money; production readiness + security gate before the first real users | 03 plan, 04, 08 |
| **External lead-time items started in week 1** | Payment-provider KYC, messaging template approvals, regulatory registrations (e.g. SMS DLT in India), app stores and domains take calendar time, not effort | 03 plan |
| **Adopt, don't build, the design system** | An accessible, maintained open-source library; the project only defines its theme | 04 ADR, 05a |
| **Two estimate sizings + velocity re-forecast** | AI speeds up coding but not reviews, devices, vendors or UAT; re-forecast from actuals after the first milestone | 03, 09 retro |
| Process kit as a template repo | Reuse across projects; improvements flow back | done: `ai-sdlc-kit` (P14) |

---

## 11. Build order for `.claude/` (after approval)

1. `sdlc-state.json` + H1 + `sdlc` skill.
2. H2, H3, H4 + `git`, `docs`, `traceability`, `security-privacy` rules.
3. H9 + `session-wrap` skill.
4. Stage skills in order: `discovery`, `requirements`, `planning`, `architecture`, `design` (ux / contract / test-spec).
5. `build`, `verify`, `qa`, `release`, `ops` skills + `testing`, `api-contract`, `ui` rules + H5, H7, H8.

   These are written stack-agnostic. Stage 04 adds the stack tooling and H6.
6. Subagents + PR template.
7. Self-tests for every hook + a dry run of a stage transition → stage 00 approved → stage 03 (Planning) starts.

---

## 12. Decisions

| # | Question | Answer (2026-12-17) |
|---|---|---|
| P1 | Gate approval | Merging the PR = approval. `/sdlc approve` does the bookkeeping |
| P2 | Team | **Solo.** No CODEOWNERS. Self-approve after Claude's automated review |
| P3 | Stage gate strictness | Hard block, overridable only by you editing `sdlc-state.json` |
| P4 | Conversation export | Automatic on every session end |
| P5 | Stories | ~~Markdown in the repo; mirror to Issues later if needed~~ superseded by P13 |
| P6 | UX review before build | **Yes**: stage 05a UX review gate; UI verified with Playwright e2e + visual + a11y (§4.3) |
| P7 | Test cases before development | **Yes**: stage 05c test spec; tests are written red first in each task (§4.2) |
| P8 | API contract | **Yes**: contract-first, with generated types, mock server and contract tests (§5.6) |
| P9 | Per-task testing | **Yes**: by change type (§5.3) |
| P10 | Auth, validation, security, load | **Yes**: §5.4 every PR / milestone, §5.5 per milestone |
| P11 | Generic process | **Yes**: project specifics live only in `CLAUDE.md` + `sdlc-state.json` |
| P12 | Design system | **Adopt an open-source design system** (chosen in stage 04 with the FE framework); 05a defines only the theme |
| P13 | Tracking | **GitHub Issues + Project board** for status, comments and backlog. `plan.md` stays the approved scope baseline; `python .claude/tools/plan.py sync` creates/updates issues (milestone only on create, so moves made on GitHub stick). PRs say `Closes #n` |
| P14 | Kit separation | Generic process = the **`ai-sdlc-kit`** repo (GitHub template). Projects get a copy under `.claude/` via `kit.py install/update`; kit files are edited only in the kit repo; project-only rules go in `.claude/rules/project/` |
| P15 | Code location | Application monorepo lives in **`codebase/`** (`apps/`, `packages/`, `infra/`), separate from docs and the kit |
