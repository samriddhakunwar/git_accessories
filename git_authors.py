"""
git_authors.py — Contributor Leaderboard

Shows who wrote a local repo: commits, lines added and lines removed per author,
with each author's share of commits. Honors .mailmap. Merge commits are skipped.
Runs `git` locally, no token needed.

Usage:
    python git_authors.py                          # current repo, all history
    python git_authors.py ../other-repo            # another repo
    python git_authors.py --since "6 months ago"   # recent work only
    python git_authors.py --json                   # results as JSON
"""
import argparse
import json
import sys

from git_local import git


def parse_log(text):
    """Parse `git log --format=%x1e%aN --numstat` into {author: {commits, added, removed}}."""
    stats = {}
    for chunk in text.split("\x1e")[1:]:
        lines = chunk.splitlines()
        s = stats.setdefault(lines[0], {"commits": 0, "added": 0, "removed": 0})
        s["commits"] += 1
        for line in lines[1:]:
            parts = line.split("\t")
            if len(parts) == 3:  # binary files show "-" instead of counts
                s["added"] += int(parts[0]) if parts[0].isdigit() else 0
                s["removed"] += int(parts[1]) if parts[1].isdigit() else 0
    return stats


def main():
    parser = argparse.ArgumentParser(description="Rank a repo's contributors by commits and lines changed.")
    parser.add_argument("path", nargs="?", default=".", help="repo path (default: current folder)")
    parser.add_argument("--since", help='only commits after this date, e.g. "2026-01-01" or "6 months ago"')
    parser.add_argument("--top", type=int, default=10, help="authors to show (default: 10, 0 = all)")
    parser.add_argument("--json", action="store_true", help="print results as JSON")
    args = parser.parse_args()

    cmd = ["log", "--no-merges", "--format=%x1e%aN", "--numstat"] + ([f"--since={args.since}"] if args.since else [])
    text = git(args.path, *cmd)
    if text is None:
        sys.exit(f"❌ Couldn't read the git log of {args.path} (not a repo, or no commits yet).")

    stats = parse_log(text)
    total = sum(s["commits"] for s in stats.values())
    rows = sorted(({"author": a, **s, "share": round(s["commits"] / total * 100, 1)} for a, s in stats.items()),
                  key=lambda r: -r["commits"])

    if args.json:
        print(json.dumps(rows, indent=2, ensure_ascii=False))
        return
    if not rows:
        print("No commits found" + (f" since {args.since}." if args.since else "."))
        return

    shown = rows[:args.top] if args.top else rows
    w = max(len(r["author"]) for r in shown)
    print(f"👥 {len(rows)} contributor{'s' * (len(rows) > 1)}, {total} commits"
          + (f" since {args.since}" if args.since else "") + "\n")
    print(f"   {'Author':<{w}}  {'Commits':>7}  {'Share':>6}  {'Added':>8}  {'Removed':>8}")
    for r in shown:
        print(f"   {r['author']:<{w}}  {r['commits']:>7}  {r['share']:>5}%  {'+' + str(r['added']):>8}  "
              f"{'-' + str(r['removed']):>8}")
    if len(shown) < len(rows):
        print(f"   ...and {len(rows) - len(shown)} more (use --top 0 to list all)")


if __name__ == "__main__":
    main()
