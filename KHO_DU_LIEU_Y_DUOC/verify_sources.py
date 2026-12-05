#!/usr/bin/env python3
"""Verify pinned top-level source checkouts; no network or upstream execution."""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

def git(path, *args):
    return subprocess.check_output(
        ["git", "-C", str(path), *args], text=True, stderr=subprocess.STDOUT
    ).strip()

def main():
    sources = json.loads((HERE / "source-lock.json").read_text(encoding="utf-8"))["sources"]
    failed = 0
    for s in sources:
        path = ROOT / s["path"]
        try:
            if not path.is_dir() or not (path / ".git").exists():
                raise ValueError("not initialized")
            if Path(git(path, "rev-parse", "--show-toplevel")).resolve() != path.resolve():
                raise ValueError("wrong checkout root")
            if git(path, "rev-parse", "HEAD") != s["commit"]:
                raise ValueError("commit mismatch")
            if git(path, "rev-parse", "HEAD^{tree}") != s["tree"]:
                raise ValueError("tree mismatch")
            if git(path, "status", "--porcelain", "--untracked-files=all"):
                raise ValueError("dirty worktree")
            print("PASS", s["repo"], s["commit"])
        except (OSError, ValueError, subprocess.CalledProcessError) as e:
            failed += 1
            print("FAIL", s["repo"], str(e))
    print(f"{len(sources)-failed}/{len(sources)} pinned checkouts verified.")
    print("Nested submodules, LFS payloads, dependencies, security and clinical content require separate checks.")
    return int(failed > 0)

if __name__ == "__main__":
    sys.exit(main())
