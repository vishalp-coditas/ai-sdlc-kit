# Git rules

- **Never commit or push on `main`** (hook H4). `main` only changes through merged PRs.
- **Branches:**
  - `stage/<nn>-<name>`: stage exit documents (merging = gate approval)
  - `feat/<story-id>-<slug>`: one story or task
  - `fix/<id>-<slug>`: bug, starting with a failing reproduction test
  - `cr/<cr-id>-<slug>`: change request to approved specs (contract, test spec, RD)
- **Commits:** conventional format with trace IDs: `type(scope): summary`.
  - Types: `feat`, `fix`, `docs`, `test`, `refactor`, `chore`, `ci`, `perf`.
  - Scope is the stage or requirement ID: `docs(03): plan v0.2`, `feat(FR-C05): pause range`, `test(TC-031): …`.
  - End with the attribution line the session requires.
- **One PR per exit document or per story.** Fill in `.github/pull_request_template.md` completely.
- **No force push. Never stage secrets** (`.env*` except `.env.example`, keys, credential files); hook H4 blocks both.
- Before pushing, pull/rebase your own branch onto `origin/main` so the PR is mergeable.
- Commit only when the user asks or when `/session-wrap` runs.
