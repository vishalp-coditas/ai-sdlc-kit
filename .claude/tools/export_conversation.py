"""Export a Claude Code session transcript (.jsonl) to a readable Markdown file.

Usage: python .claude/tools/export_conversation.py <session.jsonl> <out.md> [title]

Keeps user prompts, assistant replies and one-line tool-call summaries (for
prompt-pattern analysis). Drops thinking, tool outputs and system reminders.
Session files live in ~/.claude/projects/<project-slug>/<session-id>.jsonl
"""
import json
import re
import sys

REMINDER = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)


def tool_line(t):
    i = t.get("input", {})
    hint = i.get("description") or i.get("file_path") or i.get("intro") or i.get("pattern") or ""
    return f"> 🔧 `{t['name']}` {hint}".rstrip()


def export(src, dst, title):
    out = [f"# {title}", ""]
    turn = 0
    for line in open(src, encoding="utf8"):
        d = json.loads(line)
        if d.get("type") not in ("user", "assistant") or d.get("isMeta"):
            continue
        content = d["message"]["content"]
        if d["type"] == "user":
            if not isinstance(content, str):
                continue  # tool results
            text = REMINDER.sub("", content).strip()
            if not text:
                continue
            turn += 1
            out += ["---", "", f"## 👤 User — prompt {turn}", f"<sub>{d.get('timestamp', '')}</sub>", "", text, ""]
            continue
        for part in content:
            if part["type"] == "text" and part["text"].strip():
                out += ["### 🤖 Claude", "", part["text"].strip(), ""]
            elif part["type"] == "tool_use":
                out += [tool_line(part), ""]
    open(dst, "w", encoding="utf8", newline="\n").write("\n".join(out))
    return turn


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    n = export(src, dst, sys.argv[3] if len(sys.argv) > 3 else "Conversation")
    assert n > 0, "no user prompts found - wrong file?"
    print(f"{n} prompts -> {dst}")
