---
name: verify
description: Runs the right checks for the change just made, using the playbook §5.3 test matrix by change type (unit, integration, contract, e2e/visual/a11y, auth/validation/security, load). Reports evidence for the PR. Use after each task, or for "/verify", "run the tests", "check the UI".
---
# /verify: checks after each task

1. **Classify the change** from the diff (`git diff --stat origin/main...HEAD`). It can be more than one of: business logic · API endpoint · UI screen · background job · data migration.
2. **Always run:** format, lint, type-check, the full unit suite, and the secret scan.
3. **Then run by type** (commands come from the stack rules written in stage 04):

| Type | Run |
|---|---|
| Business logic | Unit tests for the module. Integration tests if it persists. Edge cases for BR-ids |
| API endpoint | Integration + **contract tests**. AuthN (401), authZ (403 / IDOR) and validation cases. Schema fuzz on the changed operations |
| UI screen | Component tests. **Playwright** flow. Visual snapshot at each viewport. **axe** scan. Then the `ui-reviewer` agent compares with `docs/05-design/ux/screens/` |
| Background job | Unit + integration with the real queue/DB. Idempotency (run twice = same result) |
| Data migration | Up/down on a copy of seed data. Check the app still runs on both versions |
| NFR-critical path | Short k6 smoke at the target RPS (the full load run happens in stage 07) |

4. **Report as a table:** check → result → evidence (counts, coverage %, snapshot diffs, a11y violations, p95). Mark anything skipped, and say why.
5. **A failing check blocks the PR.** Fix the code; never the test (`.claude/rules/testing.md`).
6. **New visual snapshots** become baselines only after the user approves the screenshots.
