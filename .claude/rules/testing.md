---
paths:
  - "codebase/apps/**"
  - "codebase/packages/**"
  - "**/*.test.*"
  - "**/*.spec.*"
  - "**/tests/**"
---
# Testing rules

- **Tests first.** For each task, write the tests for its TC-IDs, run them and see them **fail**, then implement until they pass.
- **Never weaken a test to make code pass.** No `.only`/`.skip`/`xit` (hook H7). No deleting assertions. No loosening expected values. If the test is wrong, the spec is wrong: raise a CR.
- **The playbook §5.3 test matrix decides what runs** for each change type: unit, integration (real DB/services in containers, not mocks of our own code), contract, e2e (Playwright), visual + accessibility, security, load.
- **Every API endpoint gets:**
  - a happy path;
  - validation failures, one per rule;
  - unauthenticated → 401;
  - wrong role → 403;
  - another user's resource → 403/404;
  - and the contract test.
- **Business rules (`BR-`)** involving money, capacity, dates or permissions need unit tests on their edge cases: boundaries, zero, limits, timezone, holidays.
- **Naming:** `TC-<id> <behaviour>`. Use Arrange-Act-Assert. One behaviour per test.
- **Test data:** use builders or factories, and seed data from fixtures. Never use real personal data. Tests must be deterministic (inject the clock, use seeded randomness, no real network).
- **Coverage:** ≥ 90% on business-rule modules, ≥ 70% overall. Coverage is a floor, not a goal.
- **UI:** Playwright drives flows using stable `data-testid` selectors. Visual snapshots are taken at agreed viewports, and an axe scan runs with no serious or critical violations. Snapshot baselines change only with user approval.
- **Flaky tests** are bugs. Fix them or quarantine them with an issue ID, never just retry.
