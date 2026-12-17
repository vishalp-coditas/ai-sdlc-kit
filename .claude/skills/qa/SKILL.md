---
name: qa
description: Stage 07 milestone verification. Full regression, e2e + visual + a11y, security suite (SAST, dependency, secret scan, DAST), load/stress/soak against NFR budgets, UAT checklist, and a test report. Use for "/qa", "verify milestone M1", "run the load test", "security scan".
---
# /qa: stage 07 (once per milestone, on staging)

**Output:** `docs/07-testing/<milestone>/test-report.md` (+ raw reports linked from it).

## Steps
1. **Freeze:** the milestone's stories are merged. Tag the release candidate `vX.Y.Z-rc.N`. Deploy to staging with seed data.
2. **Regression:** the full unit + integration + contract suites, with coverage numbers.
3. **E2E:** the full Playwright suite on staging for every role's journeys, plus visual regression and the axe scan on every screen.
4. **Security:**
   - SAST, dependency audit and secret scan: there must be no high or critical findings.
   - **DAST** (e.g. ZAP baseline or full scan) on staging.
   - Re-run the authZ matrix and the threat-model TCs.
   - Check the OWASP ASVS L1 checklist (L2 for money/PII flows).
5. **Performance** (k6 scenarios from `load-scenarios.md`):
   - **Load** at peak: p95 and error rate within budget.
   - **Stress** at 2–3×: find the breaking point, and check that it degrades gracefully.
   - **Soak** before a production release: no memory or connection leaks.
   - Lighthouse CI on the FE budgets.
6. **UAT:** walk the user through `uat-checklist.md` and record pass/fail and feedback.
7. **Report:**
   - a summary verdict (Go / No-go)
   - a table per suite
   - defects with severity
   - NFR results against their budgets
   - waivers (each one needs explicit user approval)

   Defects become `fix/` stories.

## Done when
There are no open critical or high defects, the NFR budgets are met or waived by the user, and UAT is signed off. Then `/sdlc review 07`.
