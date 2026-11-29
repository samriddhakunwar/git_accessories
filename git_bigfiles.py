"""
git_bigfiles.py — Biggest Files in History

Finds the largest files ever committed to a local repo, across all branches and
tags, and marks the ones already deleted from HEAD: those still bloat every clone
and need a history rewrite (e.g. git filter-repo) to remove. Read-only.
Runs `git` locally, no token needed.

Usage:
    python git_bigfiles.py                  # top 10 in the current repo
    python git_bigfiles.py ../other-repo    # another repo
    python git_bigfiles.py --top 25         # more results
    python git_bigfiles.py --min-kb 500     # only blobs of 500 KB or more
    python git_bigfiles.py --json           # results as JSON
"""
import argparse
import json
import subprocess
import sys

from git_local import git


def human(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024


def parse_batch(text):
    """Parse `cat-file --batch-check='%(objecttype) %(objectsize) %(rest)'` into the biggest blob per path."""
    biggest = {}
    for line in text.splitlines():
        kind, size, *path = line.split(" ", 2)
        if kind == "blob" and path and int(size) > biggest.get(path[0], 0):
            biggest[path[0]] = int(size)
    return biggest


def main():
    parser = argparse.ArgumentParser(description="Find the largest files ever committed to a git repo.")
    parser.add_argument("path", nargs="?", default=".", help="repo path (default: current folder)")
    parser.add_argument("--top", type=int, default=10, help="files to show (default: 10)")
    parser.add_argument("--min-kb", type=int, default=0, help="only files of at least this many KB")
    parser.add_argument("--json", action="store_true", help="print results as JSON")
    args = parser.parse_args()

    objects = git(args.path, "rev-list", "--objects", "--all")
    if objects is None:
        sys.exit(f"❌ {args.path} is not a git repository.")
    res = subprocess.run(["git", "-C", args.path, "cat-file", "--batch-check=%(objecttype) %(objectsize) %(rest)"],
                         input=objects, capture_output=True, text=True, encoding="utf-8")
    if res.returncode:
        sys.exit(f"❌ git cat-file failed: {res.stderr.strip()}")

    in_head = set((git(args.path, "ls-tree", "-r", "--name-only", "HEAD") or "").splitlines())
    rows = sorted(({"path": p, "bytes": b, "in_head": p in in_head} for p, b in parse_batch(res.stdout).items()
                   if b >= args.min_kb * 1024), key=lambda r: -r["bytes"])[:args.top]

    if args.json:
        print(json.dumps(rows, indent=2, ensure_ascii=False))
        return
    if not rows:
        print("No committed files found" + (f" of {args.min_kb} KB or more." if args.min_kb else " (no commits yet?)."))
        return

    print(f"📦 Largest files in the history of {args.path}\n")
    for r in rows:
        print(f"   {human(r['bytes']):>9}  {r['path']}{'' if r['in_head'] else '  🗑️ deleted, still in history'}")
    gone = [r for r in rows if not r["in_head"]]
    if gone:
        print(f"\n💡 {len(gone)} of these {'are' if len(gone) > 1 else 'is'} deleted but still in every clone "
              f"({human(sum(r['bytes'] for r in gone))}). git filter-repo can purge them (rewrites history).")


if __name__ == "__main__":
    main()
