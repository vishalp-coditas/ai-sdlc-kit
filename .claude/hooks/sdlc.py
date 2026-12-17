#!/usr/bin/env python3
"""SDLC state CLI + Claude Code hooks (process kit; see .claude/process/playbook.md §8).

CLI:   python .claude/hooks/sdlc.py status | next | set <stage> <status> | approve <stage> | selftest
Hooks: python .claude/hooks/sdlc.py hook <session-start | gate | bash-guard | post-edit | session-end>
       (payload JSON on stdin; exit 2 + stderr = block / feedback to Claude)

All project specifics live in docs/sdlc-state.json, so this file is reusable as-is (it is part of the AI-SDLC kit;
edit it in the kit repo, then `python .claude/tools/kit.py update`). Without a state file every hook is a no-op.
"""
import json
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STATE = ROOT / "docs" / "sdlc-state.json"
README = ROOT / "docs" / "README.md"
STATUSES = ["not_started", "in_progress", "in_review", "approved"]
LABEL = {"not_started": "⬜", "in_progress": "🔵 In progress", "in_review": "🟡 In review", "approved": "✅ Approved"}
WRITE_TOOLS = {"Write", "Edit", "MultiEdit", "NotebookEdit"}
SHELL_TOOLS = {"Bash", "PowerShell"}


# ---------- state ----------
def load():
    return json.loads(STATE.read_text(encoding="utf8"))


def save(st):
    STATE.write_text(json.dumps(st, indent=2, ensure_ascii=False) + "\n", encoding="utf8", newline="\n")


def by_id(st):
    return {s["id"]: s for s in st["stages"]}


def current(st):
    return next((s for s in st["stages"] if s["status"] != "approved"), None)


def unmet(st, s):
    ss = by_id(st)
    return [r for r in s.get("requires", []) if ss[r]["status"] != "approved"]


def rel(path):
    """Repo-relative POSIX path, or None if outside the repo."""
    if not path:
        return None
    try:
        r = os.path.relpath(os.path.abspath(path), ROOT).replace("\\", "/")
    except ValueError:  # different drive on Windows
        return None
    return None if r == ".." or r.startswith("../") else r


def under(r, folder):
    folder = folder.rstrip("/")
    return r == folder or r.startswith(folder + "/")


def owner(st, r):
    """Stage owning a repo-relative path (longest matching folder), or None."""
    hits = [(len(f), s) for s in st["stages"] for f in s.get("paths", []) if under(r, f)]
    return max(hits, key=lambda h: h[0])[1] if hits else None


def git(*args):
    p = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else ""


def ctx_default():
    return {"branch": None, "today": date.today().isoformat(), "read": lambda p: Path(p).read_text(encoding="utf8")}


# ---------- hooks: each returns (exit_code, message) ----------
def h_session_start(p, st, ctx):
    cur = current(st)
    rows = " | ".join(f"{s['id']} {LABEL[s['status']].split(' ')[0]}" for s in st["stages"])
    lines = [f"SDLC — project '{st['project']}', phase {st['phase']}. Playbook: .claude/process/playbook.md",
             f"Stages: {rows}"]
    if cur:
        need = unmet(st, cur)
        lines.append(f"Current stage: {cur['id']} {cur['name']} ({cur['status']}) → skill /{cur['skill']}"
                     + (f"; blocked until {', '.join(need)} approved" if need else ""))
    lines += [f"Open item: {o}" for o in st.get("open_items", [])]
    lines.append("Use /sdlc for status and next step; end sessions with /session-wrap.")
    return 0, "\n".join(lines)


def h_gate(p, st, ctx):
    if p.get("tool_name") not in WRITE_TOOLS:
        return 0, ""
    ti = p.get("tool_input", {})
    r = rel(ti.get("file_path") or ti.get("notebook_path"))
    if r is None:
        return 0, ""
    if r == "docs/sdlc-state.json":
        return 2, "Blocked (H2): change stage state only via `python .claude/hooks/sdlc.py set|approve`."
    if r in st.get("readonly", []):
        return 2, f"Blocked (H3): {r} is read-only source evidence."
    s = owner(st, r)
    if s and s["status"] == "not_started":
        need = unmet(st, s)
        why = f"needs stage(s) {', '.join(need)} approved first" if need else \
            f"start it with `python .claude/hooks/sdlc.py set {s['id']} in_progress`"
        return 2, f"Blocked by stage gate (H2): {r} belongs to stage {s['id']} {s['name']}, which is not started; {why}."
    return 0, ""


SECRET = re.compile(r"(^|[\s/'\"])(\.env(?!\.example)[\w.]*|id_rsa\w*|[\w.-]+\.pem|[\w.-]*credentials[\w.-]*\.json)(?=[\s'\"]|$)")


def h_bash_guard(p, st, ctx):
    if p.get("tool_name") not in SHELL_TOOLS:
        return 0, ""
    c = p.get("tool_input", {}).get("command", "")
    if re.search(r"\bgit\s+add\b", c) and SECRET.search(c):
        return 2, "Blocked (H4): looks like a secret file is being staged."
    # Ignore heredoc bodies and quoted text (commit messages, PR bodies, inline scripts) for the remaining checks.
    # shortcut: a script that writes the state file from inside a heredoc is not caught; H2 on Write/Edit still is.
    c = re.sub(r"<<-?\s*['\"]?(\w+)['\"]?.*?^\s*\1\s*$", "", c, flags=re.S | re.M)
    c = re.sub(r"'[^']*'|\"[^\"]*\"", '""', c)
    if "sdlc-state.json" in c and "sdlc.py" not in c and re.search(r">|sed\s+-i|\btee\b|Set-Content|Out-File|\bmv\b|\bcp\b", c):
        return 2, "Blocked (H2): change stage state only via `python .claude/hooks/sdlc.py set|approve`."
    if not re.search(r"\bgit\b", c):
        return 0, ""
    if re.search(r"\bgit\s+push\b[^;&|]*\s(--force\S*|-f)\b", c):
        return 2, "Blocked (H4): force push is not allowed."
    if re.search(r"\bgit\s+push\b[^;&|]*[\s:+](main|master)\b", c):
        return 2, "Blocked (H4): never push to main; push your branch and open a PR."
    switching = re.search(r"\bgit\s+(switch|checkout)\b", c)
    branch = ctx["branch"] if ctx["branch"] is not None else git("rev-parse", "--abbrev-ref", "HEAD")
    if not switching and branch in ("main", "master") and re.search(r"\bgit\s+(commit|push)\b", c):
        return 2, f"Blocked (H4): you are on {branch}. Create a branch (stage/<nn>-x, feat/<id>-x, fix/<id>, cr/<id>) first."
    return 0, ""


TEST_FILE = re.compile(r"(\.(test|spec|e2e)\.[cm]?[jt]sx?$|(^|/)tests?/|(^|/)test_[^/]+\.py$|_test\.(py|go)$)")
WEAKEN = re.compile(r"\b(it|test|describe)\.(only|skip)\(|\b(xit|xdescribe|fit|fdescribe)\(|@pytest\.mark\.skip|\bt\.Skip\(")


def h_post_edit(p, st, ctx):
    """H5 doc version row, H7 no weakened tests, H8 approved specs change only via a CR branch."""
    if p.get("tool_name") not in WRITE_TOOLS:
        return 0, ""
    path = p.get("tool_input", {}).get("file_path", "")
    r = rel(path)
    if r is None:
        return 0, ""
    msgs = []
    if r.startswith("docs/") and r.endswith(".md"):
        text = ctx["read"](path)
        if "| Version | Date |" in text and not re.search(rf"^\|\s*[\w.]+\s*\|\s*{ctx['today']}\s*\|", text, re.M):
            msgs.append(f"H5: {r} changed but its version table has no row dated {ctx['today']}; add one.")
    if TEST_FILE.search(r) and WEAKEN.search(ctx["read"](path)):
        msgs.append(f"H7: {r} contains .only/.skip/x-prefixed tests. Tests are never weakened; remove it or raise a CR.")
    for folder, sid in st.get("guarded_specs", {}).items():
        if under(r, folder) and by_id(st)[sid]["status"] == "approved":
            branch = ctx["branch"] if ctx["branch"] is not None else git("rev-parse", "--abbrev-ref", "HEAD")
            if not branch.startswith("cr/"):
                msgs.append(f"H8: {r} is an approved spec (stage {sid}); change it on a cr/<id> branch with a decision-log entry.")
    cmd = st.get("on_code_edit")  # H6: project's format+lint command, set in stage 04; {file} = edited path
    if cmd and (owner(st, r) or {}).get("id") == "06":
        res = subprocess.run(cmd.replace("{file}", path), shell=True, cwd=ROOT, capture_output=True, text=True)
        if res.returncode:
            msgs.append(f"H6: format/lint failed for {r}:\n{(res.stdout + res.stderr).strip()[-1500:]}")
    return (2, "\n".join(msgs)) if msgs else (0, "")


def h_session_end(p, st, ctx):
    tp, sid = p.get("transcript_path"), (p.get("session_id") or "")[:8]
    if not tp or not sid or not Path(tp).exists():
        return 0, ""
    conv = ROOT / "conversations"
    conv.mkdir(exist_ok=True)
    existing = sorted(conv.glob(f"*_{sid}*.md"))
    out = existing[0] if existing else conv / f"{ctx['today']}_{sid}.md"
    title = out.read_text(encoding="utf8").splitlines()[0].lstrip("# ") if existing else f"Session {sid} ({ctx['today']})"
    sys.path.insert(0, str(ROOT / ".claude" / "tools"))
    from export_conversation import export
    export(tp, out, title)
    return 0, ""


HOOKS = {"session-start": h_session_start, "gate": h_gate, "bash-guard": h_bash_guard,
         "post-edit": h_post_edit, "session-end": h_session_end}


# ---------- CLI ----------
def set_readme(sid, status):
    if not README.exists():
        return
    text = README.read_text(encoding="utf8")
    new = re.sub(rf"^(\| {re.escape(sid)} \|.*\|)[^|\n]*\|\s*$", lambda m: f"{m.group(1)} {LABEL[status]} |", text, flags=re.M)
    README.write_text(new, encoding="utf8", newline="\n")


def cmd_set(st, sid, status):
    s = by_id(st).get(sid)
    if not s or status not in STATUSES:
        sys.exit(f"usage: set <{'|'.join(by_id(st))}> <{'|'.join(STATUSES[:-1])}>")
    if status == "approved":
        sys.exit("use `approve <stage>`: it checks that the stage PR is merged")
    if s["status"] == "not_started" and unmet(st, s):
        sys.exit(f"stage {sid} needs {', '.join(unmet(st, s))} approved first")
    s["status"] = status
    save(st)
    set_readme(sid, status)
    print(f"{sid} {s['name']} -> {status}")


def cmd_approve(st, sid):
    s = by_id(st).get(sid)
    if not s:
        sys.exit(f"unknown stage {sid}")
    if unmet(st, s):
        sys.exit(f"stage {sid} needs {', '.join(unmet(st, s))} approved first")
    if s.get("branch", True):
        git("fetch", "-q", "origin")
        merged = git("branch", "-r", "--merged", "origin/main")
        if f"origin/stage/{sid}-" not in merged:
            sys.exit(f"stage/{sid}-* is not merged into origin/main yet. Merge the stage PR first (merge = approval, P1).")
    s["status"] = "approved"
    save(st)
    set_readme(sid, "approved")
    print(f"{sid} {s['name']} -> approved")


def cmd_status(st):
    for s in st["stages"]:
        print(f"{s['id']:>4}  {LABEL[s['status']]:<16} {s['name']:<30} /{s['skill']}")
    cur = current(st)
    print(f"\nCurrent: {cur['id']} {cur['name']}" if cur else "\nAll stages approved.")


def selftest():
    st = {"project": "t", "phase": "1", "readonly": ["docs/raw.txt"], "open_items": [],
          "guarded_specs": {"docs/spec": "S2"},
          "stages": [{"id": "S1", "name": "One", "skill": "a", "status": "approved", "requires": [], "paths": ["docs/one"]},
                     {"id": "S2", "name": "Two", "skill": "b", "status": "approved", "requires": ["S1"], "paths": ["docs/spec"]},
                     {"id": "S3", "name": "Code", "skill": "c", "status": "not_started", "requires": ["S2"], "paths": ["apps", "packages"]}]}
    files = {}
    ctx = {"branch": "feat/x", "today": "2026-01-02", "read": lambda p: files.get(rel(p), "")}
    W = lambda f, tool="Write": {"tool_name": tool, "tool_input": {"file_path": str(ROOT / f)}}
    B = lambda c: {"tool_name": "Bash", "tool_input": {"command": c}}
    cases = [
        (h_gate, W("apps/web/x.ts"), 2), (h_gate, W("packages/a/b.ts", "Edit"), 2), (h_gate, W("docs/one/a.md"), 0),
        (h_gate, W("docs/raw.txt"), 2), (h_gate, W("docs/sdlc-state.json"), 2), (h_gate, W("README.md"), 0),
        (h_gate, {"tool_name": "Write", "tool_input": {"file_path": "Z:/elsewhere/x"}}, 0),
        (h_bash_guard, B("git push --force origin feat/x"), 2), (h_bash_guard, B("git push origin main"), 2),
        (h_bash_guard, B("git push -u origin feat/x"), 0), (h_bash_guard, B("git add .env"), 2),
        (h_bash_guard, B("git add .env.example"), 0), (h_bash_guard, B("echo {} > docs/sdlc-state.json"), 2),
        (h_bash_guard, B("python .claude/hooks/sdlc.py set S3 in_progress"), 0), (h_bash_guard, B("ls"), 0),
        (h_bash_guard, B("gh pr create --body \"$(cat <<'EOF'\nblocked: git push origin main\nEOF\n)\""), 0),
        (h_bash_guard, B("git commit -m 'docs: never git push origin main'"), 0),
        (h_bash_guard, B("git add \".env.local\""), 2),
        (h_bash_guard, B("python - <<'EOF'\ntext = 'see sdlc-state.json' > 1\nEOF"), 0),
        (h_bash_guard, B("cp x docs/sdlc-state.json"), 2),
    ]
    files["docs/one/v.md"] = "| Version | Date | Change |\n|---|---|---|\n| 0.1 | 2026-01-01 | x |\n"
    files["docs/one/ok.md"] = "| Version | Date | Change |\n|---|---|---|\n| 0.2 | 2026-01-02 | y |\n"
    files["apps/web/a.test.ts"] = "it.only('x', () => {})"
    files["apps/web/b.test.ts"] = "it('x', () => {})"
    files["docs/spec/api.yaml"] = "openapi: 3.1.0"
    cases += [(h_post_edit, W("docs/one/v.md"), 2), (h_post_edit, W("docs/one/ok.md"), 0),
              (h_post_edit, W("apps/web/a.test.ts"), 2), (h_post_edit, W("apps/web/b.test.ts"), 0),
              (h_post_edit, W("docs/spec/api.yaml"), 2)]
    fails = [(f.__name__, pl["tool_input"], want, got) for f, pl, want in cases
             for got in [f(pl, st, ctx)[0]] if got != want]
    ok_main = h_bash_guard(B("git commit -m x"), st, {**ctx, "branch": "main"})[0] == 2
    ok_cr = h_post_edit(W("docs/spec/api.yaml"), st, {**ctx, "branch": "cr/1"})[0] == 0
    ok_start = "Current stage: S3" in h_session_start({}, st, ctx)[1]
    st6 = {**st, "on_code_edit": "exit 3", "stages": st["stages"][:2] + [{**st["stages"][2], "id": "06"}]}
    ok_h6 = h_post_edit(W("apps/web/b.test.ts"), st6, ctx)[0] == 2 and h_post_edit(W("docs/one/ok.md"), st6, ctx)[0] == 0
    ok_start = ok_start and ok_h6
    for f in fails:
        print("FAIL", f)
    assert not fails and ok_main and ok_cr and ok_start, "selftest failed"
    print(f"selftest ok ({len(cases) + 3} cases)")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if a[:1] == ["selftest"]:
        return selftest()
    if not STATE.exists():
        if a[:1] == ["hook"]:
            sys.exit(0)  # kit repo itself, or kit not installed yet
        sys.exit("no docs/sdlc-state.json: run `python .claude/tools/kit.py install` first")
    st = load()
    if a[:1] == ["hook"] and len(a) == 2 and a[1] in HOOKS:
        raw = sys.stdin.buffer.read().decode("utf8") if not sys.stdin.isatty() else ""
        code, msg = HOOKS[a[1]](json.loads(raw or "{}"), st, ctx_default())
        if msg:
            print(msg, file=sys.stderr if code == 2 else sys.stdout)
        sys.exit(code)
    if a[:1] == ["status"]:
        return cmd_status(st)
    if a[:1] == ["next"]:
        cur = current(st)
        return print(f"{cur['id']} {cur['name']} ({cur['status']}): run /{cur['skill']}" if cur else "All stages approved.")
    if a[:1] == ["set"] and len(a) == 3:
        return cmd_set(st, a[1], a[2])
    if a[:1] == ["approve"] and len(a) == 2:
        return cmd_approve(st, a[1])
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
