---
name: release
description: Stage 08. Prepares and performs a release, covering environments, CI/CD, DB migrations, secrets, release notes, rollback plan and post-release checks. Use for "/release", "deploy to production", "set up CI/CD", "write release notes".
---
# /release: stage 08

**Output:** `docs/08-deployment/`
- `environments.md`: local, preview, staging, production. For each: URL, infra-as-code location, secrets source, data policy.
- `runbook.md`: how to deploy, roll back, rotate secrets, and restore a backup.
- `releases/vX.Y.Z.md`: release notes.

## First release (set up once)
1. Infrastructure as code for every environment. Production data stays in the required region.
2. CI/CD:
   - every PR: lint, type, unit, integration, contract, build, e2e, SAST, dependency and secret scans
   - merge to main: deploy to staging
   - tag: deploy to production with a manual approval
3. Secrets in the platform's secret store, never in the repo. Least-privilege service accounts.
4. Observability: structured logs, error tracking, uptime and health checks, and dashboards for the NFR metrics. Alerts route to the user.
5. Backups: an automated schedule, and a **restore drill** done and recorded.

## Every release
1. The QA report (stage 07) says **Go**.
2. Version: `vX.Y.Z` (semver). Changelog from the conventional commits. Release notes list the IDs delivered and any known issues.
3. Migrations are backward-compatible (expand → migrate → contract). Rehearse them on a staging copy.
4. Deploy behind feature flags for risky features. Smoke-test production (health, login, one core journey).
5. Rollback plan stated **before** deploying: what triggers it, and the command.
6. After release: watch errors and latency for the agreed window, then update the runbook with anything learned.

## Done when
The release is tagged, production smoke tests pass, notes are published in the repo, and the rollback was tested at least once on staging. Then `/sdlc review 08`.
