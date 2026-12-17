---
name: design
description: Stage 05, in three gated sub-stages. 05a UX design (design system + clickable prototype), 05b API contract and data model, 05c test specification (TC-IDs from acceptance criteria, including auth, validation, security and load cases). Use for "/design ux", "/design contract", "/design test-spec", or "design milestone M1".
---
# /design: stage 05 (a → b → c, each with its own gate)

Design **one milestone at a time**: only the stories in the next milestone.

| Sub-stage | Command | Read | Output |
|---|---|---|---|
| 05a | `/design ux` | [ux.md](ux.md) | `docs/05-design/ux/` |
| 05b | `/design contract` | [contract.md](contract.md) | `docs/05-design/contract/` |
| 05c | `/design test-spec` | [test-spec.md](test-spec.md) | `docs/05-design/test-spec/` |

**For each sub-stage:**
1. Run `/sdlc start <05a|05b|05c>`.
2. Read its file and do its steps.
3. Run `/sdlc review`.
4. The user merges, then run `/sdlc approve`.

Once 05c is approved, stories in that milestone meet the Definition of Ready, and `/build` can start.
