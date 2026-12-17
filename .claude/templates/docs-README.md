# Project documents: SDLC index

Every stage gets its own numbered folder. A folder is created only when its stage starts.
Machine-readable state: [sdlc-state.json](sdlc-state.json). Change it only with `python .claude/hooks/sdlc.py set|approve` (or `/sdlc`), which also updates the Status column below.
Playbook: [.claude/process/playbook.md](../.claude/process/playbook.md).

| # | Stage | Folder | Exit document | Status |
|---|---|---|---|---|
| 00 | Process setup | `.claude/` (kit) | Playbook + installed kit, `CLAUDE.md` profile | 🔵 In progress |
| 01 | Discovery | `01-discovery/` | Analysis + decision questionnaire | ⬜ |
| 02 | Requirements | `02-requirements/` | Requirements document | ⬜ |
| 03 | Planning | `03-planning/` | Plan + traceability + GitHub issues | ⬜ |
| 04 | Architecture | `04-architecture/` | Architecture doc, ADRs, threat model, NFR budgets | ⬜ |
| 05a | UX design | `05-design/ux/` | Theme on the adopted design system + prototype | ⬜ |
| 05b | API contract and data model | `05-design/contract/` | Contract, data model, auth matrix | ⬜ |
| 05c | Test specification | `05-design/test-spec/` | Test cases (TC-IDs) | ⬜ |
| 06 | Development | `../codebase/` | Merged PRs per story | ⬜ |
| 07 | Verification | `07-testing/` | Test report per milestone | ⬜ |
| 08 | Release | `08-deployment/` | Environments, runbook, release notes | ⬜ |
| 09 | Operations | `09-operations/` | Monitoring, incidents, retros | ⬜ |
