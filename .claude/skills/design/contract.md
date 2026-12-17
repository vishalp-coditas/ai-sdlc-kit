# 05b: API contract and data model

**Output (`docs/05-design/contract/`):**
- `openapi.yaml`, or the stack's equivalent chosen in its ADR. It moves to `codebase/packages/contract/` once code starts.
- `data-model.md`: entities, fields, constraints, indexes, state machines, ERD.
- `auth-model.md`: roles × operations matrix, token model.

## Steps
1. **Data model:**
   - Entities from the RD domain, with a state machine for each stateful entity (allowed transitions and the actor who can make each).
   - DB-level constraints for invariants (e.g. capacity caps, ledger balance) so the rule holds even if code is wrong.
2. **Operations:**
   - One per story need.
   - Each has: `operationId`, roles, request/response schemas with bounds and `additionalProperties: false`, error responses (shared error model), idempotency key where retries happen, pagination for lists, and `x-req: [IDs]`.
3. **Auth matrix:** for every role × operation: allow, deny, or own-only. This drives the 05c authZ tests.
4. **Events/jobs** (if any): schemas and triggers for webhooks, scheduled jobs and offline sync payloads.
5. **Validate:**
   - Lint the contract (e.g. Spectral).
   - Generate a mock server and click through the UX flows against it to prove the contract can serve every screen.
6. Review with the user.

## Done when
Every story operation is defined, the lint is clean, the auth matrix is complete, the mock server serves every 05a screen, and the data model enforces the invariants.
