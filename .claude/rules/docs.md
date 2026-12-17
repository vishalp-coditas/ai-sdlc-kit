---
paths:
  - "docs/**"
---
# Documentation rules

- **Version table.** Every versioned doc starts with `| Version | Date | Change |`. Any edit adds or updates a row dated today (hook H5 warns).
- **Source-of-truth order.** decision record (questionnaire) → requirements (RD) → plan → architecture/ADRs → contract → test spec. If a downstream doc disagrees with an upstream one, fix the downstream doc. Never adjust the upstream doc to match.
- **Never rewrite decision history.** Changed answers go in the questionnaire's **Decision log** (date, old, new, why). Superseded text is struck through, never deleted.
- **Link, don't copy.** Refer to an ID (`BR-12`, `FR-C05`, `TC-031`, `ADR-003`) and link to it rather than restating its content.
- **IDs are permanent.** Never renumber or reuse an ID. Deprecated IDs stay, marked ~~deprecated~~.
- **Questions to the user** follow the questionnaire pattern: question → assessment → recommended default → `Answer: TBD`.
- **Stage folders** follow `docs/README.md`. A folder exists only once its stage has started (hook H2).
- `docs/sdlc-state.json` changes only through `python .claude/hooks/sdlc.py set|approve`.
- Raw source evidence (transcripts, client files) is read-only (hook H3).
