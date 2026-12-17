# Conversations

These are exported Claude Code sessions, kept for **prompt-pattern analysis**: which prompts worked, how many turns each stage took, and where rework happened. The `/ops retro` skill reviews them each milestone.

**Naming:** `YYYY-MM-DD_<session-id-8>_<topic>.md`. The SessionEnd hook writes or updates `YYYY-MM-DD_<session-id-8>.md` automatically; `/session-wrap` adds the topic.

**What's kept:** user prompts (with timestamps), Claude's replies, and a one-line note for each tool call. Thinking, tool outputs and system reminders are dropped.

**Export by hand:**

```powershell
python .claude/tools/export_conversation.py "<path to session .jsonl>" conversations/<name>.md "<title>"
```

| # | File | Stage | Summary |
|---|---|---|---|
