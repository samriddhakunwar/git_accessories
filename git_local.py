"""
git_local.py — Local Repos Check-up

Scans a folder for git repositories and reports the ones that need attention:
uncommitted changes, unpushed or unpulled commits, stashes, no upstream branch,
or an upstream that was deleted. Runs `git` locally, no GitHub API or token needed.
Read-only (it never fetches, so ahead/behind is as of your last fetch).
Exits 1 if any repo needs attention.

Usage:
    python git_local.py D:/projects      # repos under D:/projects that need attention
    python git_local.py --all            # also list clean repos
    python git_local.py --depth 5        # look deeper than 3 folder levels
    python git_local.py --json           # results as JSON, for piping
"""
import argparse
import json
import os
import re
import subprocess
import sys

SKIP_DIRS = {"node_modules", "venv", "__pycache__", "dist", "build"}
BRANCH_RE = re.compile(r"^## (?:No commits yet on )?(?P<branch>.+?)(?:\.\.\.(?P<upstream>\S+))?(?: \[(?P<track>.+)\])?$")


def find_repos(root, depth):
    """Yield paths of git repos under root, not descending into repos, hidden dirs or SKIP_DIRS."""
    root = os.path.abspath(root)
    for dirpath, dirnames, _ in os.walk(root):
        if os.path.exists(os.path.join(dirpath, ".git")):
            dirnames.clear()
            yield dirpath
        elif dirpath[len(root):].count(os.sep) >= depth:
            dirnames.clear()
        else:
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]


def git(path, *args):
    """stdout of a git command in `path`, or None if it failed."""
    try:
        res = subprocess.run(["git", "-C", path, *args], capture_output=True, text=True, encoding="utf-8")
    except FileNotFoundError:
        sys.exit("❌ git is not installed or not on PATH.")
    return res.stdout if res.returncode == 0 else None


def parse_status(text):
    """Parse `git status --porcelain --branch` output into branch, upstream, ahead/behind and dirty count."""
    lines = text.splitlines()
    m = BRANCH_RE.match(lines[0]) if lines else None
    track = (m and m["track"]) or ""

    def num(word):
        x = re.search(rf"{word} (\d+)", track)
        return int(x[1]) if x else 0

    return {
        "branch": m["branch"] if m else "?",
        "upstream": m["upstream"] if m else None,
        "gone": track == "gone",
        "ahead": num("ahead"),
        "behind": num("behind"),
        "dirty": sum(1 for line in lines[1:] if line.strip()),
    }


def problems(s):
    out = []
    if s["dirty"]:
        out.append(f"{s['dirty']} uncommitted")
    if s["ahead"]:
        out.append(f"{s['ahead']} unpushed")
    if s["behind"]:
        out.append(f"{s['behind']} to pull")
    if s.get("stashes"):
        out.append(f"{s['stashes']} stash{'es' * (s['stashes'] > 1)}")
    if s["gone"]:
        out.append("upstream deleted")
    elif not s["upstream"] and s["branch"] != "HEAD (no branch)":
        out.append("no upstream")
    return out


def main():
    parser = argparse.ArgumentParser(description="Find local git repos with uncommitted or unpushed work.")
    parser.add_argument("root", nargs="?", default=".", help="folder to scan (default: current folder)")
    parser.add_argument("--depth", type=int, default=3, help="max folder depth to search (default: 3)")
    parser.add_argument("--all", action="store_true", help="also show clean repos")
    parser.add_argument("--json", action="store_true", help="print results as JSON")
    args = parser.parse_args()

    rows = []
    for path in find_repos(args.root, args.depth):
        status = git(path, "status", "--porcelain=v1", "--branch")
        if status is None:
            continue  # broken or unreadable repo
        s = parse_status(status)
        s["stashes"] = len((git(path, "stash", "list") or "").splitlines())
        s["path"] = os.path.relpath(path, args.root)
        s["problems"] = problems(s)
        rows.append(s)

    needy = [r for r in rows if r["problems"]]
    shown = rows if args.all else needy
    if args.json:
        print(json.dumps(shown, indent=2))
    elif not rows:
        print(f"No git repos found under {os.path.abspath(args.root)} (depth {args.depth}).")
    else:
        print(f"🗂️  {len(rows)} repos under {os.path.abspath(args.root)}, {len(needy)} need attention\n")
        if not shown:
            print("✨ Everything is committed and pushed.")
        else:
            w = max(len(r["path"]) for r in shown)
            bw = max(len(r["branch"]) for r in shown)
            for r in shown:
                print(f"{'⚠️ ' if r['problems'] else '✅'} {r['path']:<{w}}  {r['branch']:<{bw}}  "
                      f"{', '.join(r['problems']) or 'clean'}")
    sys.exit(1 if needy else 0)


if __name__ == "__main__":
    main()
