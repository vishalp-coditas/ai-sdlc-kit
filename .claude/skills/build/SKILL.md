---
name: build
description: Stage 06 development loop for ONE story or task. Definition of Ready check, tests first from TC-IDs (red), smallest implementation (green), verify with the test matrix, review, PR. Use for "/build S-12", "implement story X", "start the next story".
---
# /build <story-id>: one story per run

## 1. Ready
- Read the story in `docs/03-planning/`, its requirement IDs in the RD, its TCs in `docs/05-design/test-spec/`, its operations in the contract and its screens in `docs/05-design/ux/`.
- **Definition of Ready:** the story has requirement IDs and acceptance criteria; UX is approved (if it has UI); contract operations exist (if it has an API); TCs exist; dependencies are merged.
- If any of these is missing, **stop** and report the gap.
- Run `git switch main && git pull && git switch -c feat/<story-id>-<slug>`. Move the story's GitHub issue to **In progress** on the board.
- Restate the plan to the user in 3–5 lines: files and modules touched, and TCs to implement. Ask only if something is ambiguous.

## 2. Tests first (red)
- Write automated tests for **every TC of this story**, named `TC-nnn …`, at the level the TC says.
- Run them and confirm they **fail for the right reason**.
- Commit: `test(<story-id>): TC-… red`.

## 3. Implement (green)
- Write the smallest code that passes, using the code generated from the contract, the design-system components, and the stack rules.
- **Never edit a test to make it pass.** If a TC looks wrong, stop and raise a CR (`/requirements cr`).

## 4. Verify
Run `/verify` for this change type (playbook §5.3). Everything required must be green, including all earlier tests.

## 5. Review
- Run `/code-review`.
- Run `/security-review` if the change touches auth, money, PII, permissions or uploads.
- Fix the findings.
- For UI, run the `ui-reviewer` agent against `docs/05-design/ux/screens/`.

## 6. PR and close
- Run `/session-wrap`: commit, push, PR with the template (IDs, `Closes #<issue>`, test evidence, screenshots).
- After the user merges: the issue closes through `Closes #n`. Fill in the TC-IDs, Tests and PRs columns in `traceability.md`.

## Definition of Done (playbook §5.2)
- The TCs and earlier tests pass.
- Coverage ≥ 90% on business-rule code.
- Lint and types are clean.
- No high or critical security findings.
- UI matches the approved UX and has no serious a11y violations.
- Docs and traceability are updated, and the PR is merged.
