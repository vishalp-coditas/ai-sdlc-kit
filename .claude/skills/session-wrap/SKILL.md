---
name: session-wrap
description: Close a work session properly. Updates the stage docs and index, exports the conversation, commits on the right branch, pushes and opens or refreshes the PR. Use at the end of a session or when the user says "wrap up", "commit this", "push it".
---
# /session-wrap

1. **Branch check.** `git rev-parse --abbrev-ref HEAD` must not be `main`. If it is, create the right branch (`.claude/rules/git.md`).
2. **Docs consistency:**
   - Versioned docs you changed have a row dated today (hook H5).
   - `docs/README.md` statuses match `python .claude/hooks/sdlc.py status`.
   - Decision changes are in the Decision log.
3. **Traceability.**
   - If `plan.md` changed: run `python .claude/tools/plan.py check` (must pass), then `python .claude/tools/plan.py sync`.
   - If stories closed: fill in the TC-IDs, Tests and PRs columns in `traceability.md`.
4. **Conversation export:**
   - Find this session's transcript: the newest `.jsonl` in `~/.claude/projects/<project-slug>/`.
   - Run `python .claude/tools/export_conversation.py <jsonl> conversations/<file>.md "<title>"`.
   - The file is `YYYY-MM-DD_<session-id-8>_<topic>.md`. Reuse the existing file for this session id if there is one.
   - Add or refresh the row in `conversations/README.md`.
   - The SessionEnd hook (H9) re-exports at exit to capture the last turns. That tail is committed by the next session's wrap.
5. **Commit:** conventional message with IDs (`.claude/rules/git.md`). Stage only the files this session touched. Never stage secrets.
6. **Push** the branch. **PR:** if none exists, `gh pr create --fill` with `.github/pull_request_template.md` filled in; otherwise the push updates it. Report the PR URL.
7. **Summary to the user:** what changed, where the PR is, what's next (`/sdlc next`), and anything not verified.
