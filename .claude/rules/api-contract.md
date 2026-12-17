---
paths:
  - "docs/05-design/contract/**"
  - "codebase/packages/contract/**"
  - "codebase/apps/**/api/**"
  - "codebase/apps/**/routes/**"
---
# API contract rules

- **Contract first.** An endpoint exists in the approved contract (e.g. OpenAPI) **before** any FE or BE code uses it.
- **Generated, not hand-written:** server types and validators, the typed FE client and the mock server all come from the contract. Never hand-edit generated files.
- **Every operation defines:**
  - an `operationId`
  - the auth requirement and allowed roles
  - request and response schemas with bounds (`minLength`, `maximum`, `format`, `enum`), and `additionalProperties: false`
  - error responses using the shared error model
  - the requirement IDs it serves (`x-req: [FR-C05, BR-11]`)
- **One error model** across the API: `{code, message, correlationId, details[]}`.
- **Versioning:** additive changes are fine. Breaking changes need a CR, a version bump and a migration note.
- **Contract tests** run in CI. The BE must conform, and schema-based fuzzing must find no 5xx.
- **Changes to an approved contract** go on a `cr/` branch with a decision-log entry (hook H8).
