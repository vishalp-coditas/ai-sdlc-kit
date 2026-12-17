# Security and privacy rules

- **Secrets:** never in code, docs, tests, logs or commits. Use env vars and commit only `.env.example` with placeholder values. Hook H4 blocks staging secret files.
- **Confidential material:** client transcripts, client names and real personal data stay in this private repo and never go to external services, prompts for third-party tools, or public issues.
- **AuthN:** use proven libraries, never hand-rolled crypto. Tokens are short-lived with refresh, revocable on logout, and OTP and login endpoints are rate-limited.
- **AuthZ:** deny by default. Check permissions **on the server** for every request, by role **and** ownership (no IDOR). The UI hiding a button is not security.
- **Validation:** validate every external input at the boundary against the contract schema (type, bounds, format, size). Reject unknown fields. Use parameterised queries only.
- **Errors:** clients get a generic message plus a correlation ID, never stack traces, SQL or internal paths.
- **PII and sensitive data:**
  - Collect the minimum.
  - Encrypt at rest where supported.
  - Mask PII in logs.
  - Record explicit consent for sensitive categories (e.g. health or allergy data).
  - Support deletion.
  - Keep data in the region the project requires.
- **Dependencies:** pin versions, run audits in CI, and add no dependency for a few lines of code.
- **Every PR:** run `/security-review` for changes touching auth, money, PII, file upload or permissions. The test matrix in playbook §5.4 applies.
