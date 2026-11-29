"""
git_branches.py — Branch Cleanup Helper

Lists the local branches of a repo that are safe or worth cleaning up: already
merged into the base branch, upstream deleted on the remote, or no commits in
N days. It never deletes anything; it prints the commands for you to run.
Runs `git` locally, no token needed.

Usage:
    python git_branches.py                 # current repo, base auto-detected
    python git_branches.py ../other-repo   # another repo
    python git_branches.py --base develop  # compare against another base branch
    python git_branches.py --days 30       # call branches stale after 30 days
    python git_branches.py --json          # results as JSON
"""
import argparse
import json
import sys
import time

from git_local import git


def detect_base(path):
    """origin's default branch if known, else main or master."""
    head = git(path, "symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    candidates = [head.strip().removeprefix("origin/")] if head else []
    for name in candidates + ["main", "master"]:
        if git(path, "rev-parse", "--verify", "--quiet", f"refs/heads/{name}") is not None:
            return name
    return None


def classify(branches, merged, now, days, skip):
    """branches: [(name, commit_unix_time, upstream_track)]. Returns rows with a reason, or None if fine."""
    rows = []
    for name, ts, track in branches:
        if name in skip:
            continue
        age = int((now - ts) // 86400)
        if name in merged:
            reason = "merged"
        elif track == "[gone]":
            reason = "upstream deleted"
        elif age >= days:
            reason = f"stale ({age}d)"
        else:
            continue
        rows.append({"branch": name, "age_days": age, "reason": reason})
    return rows


def main():
    parser = argparse.ArgumentParser(description="Find local branches that are merged, orphaned or stale.")
    parser.add_argument("path", nargs="?", default=".", help="repo path (default: current folder)")
    parser.add_argument("--base", help="base branch (default: origin's default, else main/master)")
    parser.add_argument("--days", type=int, default=90, help="days without commits before a branch is stale")
    parser.add_argument("--json", action="store_true", help="print results as JSON")
    args = parser.parse_args()

    if git(args.path, "rev-parse", "--git-dir") is None:
        sys.exit(f"❌ {args.path} is not a git repository.")
    base = args.base or detect_base(args.path)
    if not base or git(args.path, "rev-parse", "--verify", "--quiet", base) is None:
        sys.exit("❌ Couldn't find a base branch. Pass one with --base.")

    refs = git(args.path, "for-each-ref", "--format=%(refname:short)%00%(committerdate:unix)%00%(upstream:track)",
               "refs/heads") or ""
    branches = [(n, int(ts), track) for n, ts, track in (line.split("\0") for line in refs.splitlines())]
    merged = set((git(args.path, "branch", "--merged", base, "--format=%(refname:short)") or "").split())
    current = (git(args.path, "branch", "--show-current") or "").strip()
    rows = classify(branches, merged, time.time(), args.days, skip={base, current})

    if args.json:
        print(json.dumps(rows, indent=2))
        return
    if not rows:
        print(f"✨ All {len(branches)} branches look active (base: {base}).")
        return

    w = max(len(r["branch"]) for r in rows)
    print(f"🌿 {len(rows)} of {len(branches)} branches could be cleaned up (base: {base})\n")
    for r in rows:
        print(f"   {r['branch']:<{w}}  {r['reason']}")
    safe = [r["branch"] for r in rows if r["reason"] == "merged"]
    rest = [r["branch"] for r in rows if r["reason"] != "merged"]
    if safe:
        print(f"\n🧹 Safe to delete (already merged):\n   git branch -d {' '.join(safe)}")
    if rest:
        print(f"\n⚠️  Not merged into {base}, check before deleting with -D:\n   git branch -D {' '.join(rest)}")


if __name__ == "__main__":
    main()
