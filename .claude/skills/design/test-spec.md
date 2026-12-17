# 05c: test specification (written before any code)

**Output (`docs/05-design/test-spec/`):**
- `test-cases.md`: one table per story.
- `security-cases.md`
- `load-scenarios.md`
- `uat-checklist.md`

## Test case format
`| TC-nnn | Story | Req IDs | Level | Preconditions | Steps | Expected | Contract op / Screen |`

Level is one of: unit, integration, contract, e2e, visual, a11y, security, load.

## Steps
1. **Functional:** for every acceptance criterion, write a happy-path case, the boundary cases (limits, zero, max, dates/timezones/holidays) and the failure cases.
2. **Validation:** for every input field, one invalid case per schema rule (type, bounds, format, required, unknown field).
3. **AuthN:** unauthenticated, expired token, revoked token, OTP or login brute-force limit.
4. **AuthZ:** a case for **every cell** of the 05b auth matrix: allowed role, denied role, another user's resource (IDOR).
5. **Security:** one or more cases per threat-model mitigation (injection, mass assignment, rate limits, file upload, error leakage, secrets in responses).
6. **UI:** for every 05a screen, an e2e flow, a visual snapshot at each viewport, and an a11y scan, with each state covered.
7. **Load:** scenarios from the NFR budgets (peak users/RPS, p95, error rate) for the critical paths: load, stress (2–3×) and soak.
8. **UAT checklist:** the user-visible journeys per role, in plain language.
9. **Coverage check:** the `trace-checker` agent confirms every requirement in the milestone has ≥ 1 TC, and every TC has a requirement.

## Done when
There are no requirements without TCs, every auth-matrix cell has a TC, there is a TC for each threat mitigation, and the load scenarios have numeric pass criteria. Approved TCs are **frozen**: changes need a CR (hook H8).
