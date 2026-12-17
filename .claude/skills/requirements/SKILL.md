---
name: requirements
description: Stage 02, plus change requests in any stage. Builds or updates the Requirements Document (business rules, functional and non-functional requirements, acceptance criteria) from the decision questionnaire, and runs change requests with impact analysis. Use for "/requirements", "write the RD", "change request", "the client changed X".
---
# /requirements: stage 02 and change requests

## Build the RD (`docs/02-requirements/RD-<phase>.md`)
Sections, in order:
1. Summary
2. Scope in/out
3. Users and apps
4. Glossary
5. **Business rules** `BR-nn`, grouped by domain, each citing `[Qn]`
6. Operating timeline (if the domain has one)
7. **Functional requirements** `FR-<app><nn>` as user stories, each with **acceptance criteria** (testable; Given/When/Then where it helps)
8. Notifications
9. Finance/ledger (if money moves)
10. **NFRs** `NFR-nn` with **numbers** (latency, availability, scale, devices)
11. Assumptions `A-n` → push them back to the questionnaire as questions and convert to confirmed decisions
12. Next-phase backlog
13. Traceability (source requirement → BR/FR)

Each acceptance criterion must be checkable by a test. Rewrite vague ones ("fast", "easy") into measurable ones.

## Change request (`/requirements cr`)
1. Assign `CR-nn`. Create the branch `cr/<nn>-<slug>`.
2. Add a Decision-log entry in the questionnaire: date, Q, old, new, why.
3. **Impact check:** list every affected `BR/FR/NFR`, story, contract operation, TC and code module (grep for the IDs). Show this to the user before editing.
4. Update in source-of-truth order: questionnaire → RD → plan → contract → test spec → tests → code. Bump the version on each doc.
5. Open a PR titled `cr(CR-nn): …`.

## Done when
Every FR has acceptance criteria, every NFR has a number, no `A-` is unconfirmed, and the traceability table is complete. Then `/sdlc review 02`.
