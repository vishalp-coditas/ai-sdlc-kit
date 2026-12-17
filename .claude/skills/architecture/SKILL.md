---
name: architecture
description: Stage 04. Decides the tech stack and architecture with ADRs, monorepo layout, threat model and NFR budgets, then writes the stack-specific coding rules and the format/lint hook. Use for "/architecture", "choose the tech stack", "write an ADR".
---
# /architecture: stage 04

**Output:** `docs/04-architecture/`
- `architecture.md`: context diagram, components, data flow, deployment view, monorepo layout.
- `adr/ADR-nnn-<slug>.md`, one per decision.
- `threat-model.md`
- `nfr-budgets.md`

## Steps
1. **Drivers:** list the NFRs, constraints (team size, budget, region, devices, offline needs) and the riskiest requirements. These are the decision criteria.
2. **Per decision**, write an ADR:
   - context
   - 2–3 options
   - criteria table
   - **recommendation**
   - consequences
   - status

   Decisions to cover: language/runtime, FE framework(s), **design-system library (adopt open-source: accessible, themeable, maintained)**, BE framework, DB, auth, hosting/region, monorepo tool, API style + contract tooling, test tooling (unit, integration, contract, e2e/visual, load, SAST/DAST), CI/CD, IaC, observability.

   Prefer boring, well-supported tools. The user picks; record the answer in the ADR.
3. **Monorepo layout:** `codebase/apps/<app>`, `codebase/packages/<shared>` (contract, ui, config, domain…), and where tests live.
4. **Threat model (light STRIDE):** assets, actors, trust boundaries, then the top threats and their mitigations. Every mitigation becomes a security TC in 05c.
5. **NFR budgets:** numeric targets for p95 latency, throughput (peak RPS), availability, page load and bundle size, and RTO/RPO. These are the pass/fail lines for the load tests.
6. **Write stack tooling into the process kit:**
   - `.claude/rules/<stack>.md` with conventions, folder structure, naming and error handling.
   - Add hook **H6** in `.claude/settings.json`: a PostToolUse format+lint command on code files.
   - Fill in the CI pipeline plan (playbook §9).

## Done when
Every decision has an accepted ADR, the threat model is reviewed, the budgets are numeric, and the stack rules and H6 are committed. Then `/sdlc review 04`.
