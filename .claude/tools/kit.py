"""Install or update the AI-SDLC kit in a project.

  python .claude/tools/kit.py install --from <kit path or git URL> [--to <project dir>]
  python .claude/tools/kit.py update  --from <kit path or git URL> [--to <project dir>]
  python .claude/tools/kit.py files [<dir>]     list the kit-owned files in a checkout
  python .claude/tools/kit.py selftest

--to defaults to the repo this script sits in. Kit-owned files (OWNED) are overwritten, and files the kit
dropped since the last install are deleted. Nothing else is touched: project rules in .claude/rules/project/,
settings.local.json, docs, conversations and code. Project scaffolding (SCAFFOLD) is created from the
templates only when missing. .claude/kit.lock records the kit version and the files installed.
"""
import filecmp
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

OWNED = [".claude/skills/**", ".claude/rules/*.md", ".claude/agents/**", ".claude/hooks/**", ".claude/tools/**",
         ".claude/process/**", ".claude/templates/**", ".claude/settings.json",
         ".github/pull_request_template.md", ".gitattributes"]
SCAFFOLD = {"CLAUDE.md": "CLAUDE.md", "docs/sdlc-state.json": "sdlc-state.json", "docs/README.md": "docs-README.md",
            "conversations/README.md": "conversations-README.md", ".gitignore": "gitignore"}
LOCK = ".claude/kit.lock"


def owned(root):
    root, out = Path(root), set()
    for g in OWNED:
        hits = (root / g[:-3]).rglob("*") if g.endswith("/**") else root.glob(g)
        out |= {p.relative_to(root).as_posix() for p in hits if p.is_file() and "__pycache__" not in p.parts}
    return sorted(out)


def resolve_source(src):
    if Path(src).is_dir():
        return Path(src), None
    tmp = tempfile.mkdtemp(prefix="kit-")
    subprocess.run(["git", "clone", "-q", "--depth", "1", src, tmp], check=True)
    return Path(tmp), tmp


def version(src):
    p = subprocess.run(["git", "-C", str(src), "describe", "--tags", "--always", "--dirty"], capture_output=True, text=True)
    return p.stdout.strip() or "unknown"


def apply(src, dst, source_label):
    src, dst = Path(src).resolve(), Path(dst).resolve()
    if src == dst:
        sys.exit("source and target are the same checkout")
    new = owned(src)
    if not new:
        sys.exit(f"{src} has no kit files")
    lock_path = dst / LOCK
    old = json.loads(lock_path.read_text(encoding="utf8"))["files"] if lock_path.exists() else []
    changed = removed = created = 0
    for f in new:
        a, b = src / f, dst / f
        if not b.exists() or not filecmp.cmp(a, b, shallow=False):
            b.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(a, b)
            changed += 1
    for f in sorted(set(old) - set(new)):
        if (dst / f).exists():
            (dst / f).unlink()
            removed += 1
    for target, tpl in SCAFFOLD.items():
        if not (dst / target).exists() and (src / ".claude/templates" / tpl).exists():
            (dst / target).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src / ".claude/templates" / tpl, dst / target)
            created += 1
    lock = {"kit": version(src), "source": source_label, "files": new}
    lock_path.write_text(json.dumps(lock, indent=2) + "\n", encoding="utf8", newline="\n")
    print(f"kit {lock['kit']} -> {dst}: {changed} updated, {removed} removed, {created} scaffold files created")


def selftest():
    with tempfile.TemporaryDirectory() as t:
        src, dst = Path(t, "kit"), Path(t, "proj")
        for f, body in {".claude/skills/a/SKILL.md": "a", ".claude/skills/b/SKILL.md": "b", ".claude/rules/git.md": "g",
                        ".claude/templates/CLAUDE.md": "tpl", ".claude/settings.json": "{}"}.items():
            (src / f).parent.mkdir(parents=True, exist_ok=True)
            (src / f).write_text(body)
        (dst / ".claude/rules/project").mkdir(parents=True)
        (dst / ".claude/rules/project/stack.md").write_text("mine")
        (dst / "CLAUDE.md").parent.mkdir(exist_ok=True)
        apply(src, dst, "test")
        assert (dst / ".claude/skills/b/SKILL.md").read_text() == "b"
        assert (dst / "CLAUDE.md").read_text() == "tpl", "scaffold created when missing"
        (dst / "CLAUDE.md").write_text("project profile")
        (src / ".claude/skills/b/SKILL.md").unlink()
        (src / ".claude/rules/git.md").write_text("g2")
        apply(src, dst, "test")
        assert not (dst / ".claude/skills/b/SKILL.md").exists(), "dropped kit file removed"
        assert (dst / ".claude/rules/git.md").read_text() == "g2", "kit file updated"
        assert (dst / ".claude/rules/project/stack.md").read_text() == "mine", "project rule untouched"
        assert (dst / "CLAUDE.md").read_text() == "project profile", "scaffold never overwritten"
    print("selftest ok")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    here = Path(__file__).resolve().parents[2]
    if a[:1] == ["selftest"]:
        return selftest()
    if a[:1] == ["files"]:
        return print("\n".join(owned(a[1] if len(a) > 1 else here)))
    if a[:1] in (["install"], ["update"]) and "--from" in a:
        src_arg = a[a.index("--from") + 1]
        dst = a[a.index("--to") + 1] if "--to" in a else here
        src, tmp = resolve_source(src_arg)
        try:
            apply(src, dst, src_arg)
        finally:
            if tmp:
                shutil.rmtree(tmp, ignore_errors=True)
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
