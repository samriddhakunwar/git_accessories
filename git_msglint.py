"""
git_msglint.py — Commit Message Linter

Checks the commit messages of a local repo for common problems: long or tiny
subjects, a trailing period, a missing blank line before the body, leftover
fixup!/squash!/WIP commits and, optionally, the Conventional Commits format.
Runs `git` locally, no token needed. Merge commits are skipped. Exits 1 if
anything is flagged, so it can gate CI.

Usage:
    python git_msglint.py                        # last 50 commits of the current repo
    python git_msglint.py -n 200 ../other-repo   # last 200 commits of another repo
    python git_msglint.py --range origin/main..HEAD --conventional   # just this branch
    python git_msglint.py --json                 # results as JSON
"""
import argparse
import json
import re
import subprocess
import sys

MAX_SUBJECT = 72
MIN_SUBJECT = 10
CONVENTIONAL_RE = re.compile(r"^(feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)(\([^)]+\))?!?: \S")


def lint(message, conventional=False):
    """List of problems with one commit message."""
    lines = message.strip("\n").splitlines() or [""]
    subject = lines[0].strip()
    issues = []
    if len(subject) > MAX_SUBJECT:
        issues.append(f"subject is {len(subject)} chars (max {MAX_SUBJECT})")
    if len(subject) < MIN_SUBJECT:
        issues.append("subject too short to be useful")
    if subject.endswith("."):
        issues.append("subject ends with a period")
    if re.match(r"(fixup!|squash!|amend!|wip\b)", subject, re.I):
        issues.append("leftover fixup/squash/WIP commit")
    if len(lines) > 1 and lines[1].strip():
        issues.append("no blank line after subject")
    if conventional and not CONVENTIONAL_RE.match(subject):
        issues.append("not a Conventional Commit (type(scope): subject)")
    return issues


def main():
    parser = argparse.ArgumentParser(description="Lint commit messages in a local git repo.")
    parser.add_argument("path", nargs="?", default=".", help="repo path (default: current folder)")
    parser.add_argument("-n", type=int, default=50, help="number of recent commits to check (default: 50)")
    parser.add_argument("--range", help="revision range instead of -n, e.g. origin/main..HEAD")
    parser.add_argument("--conventional", action="store_true", help="require Conventional Commits format")
    parser.add_argument("--json", action="store_true", help="print results as JSON")
    args = parser.parse_args()

    rev = [args.range] if args.range else ["-n", str(args.n)]
    try:
        res = subprocess.run(["git", "-C", args.path, "log", "--no-merges", "--format=%h%x00%B%x1e", *rev],
                             capture_output=True, text=True, encoding="utf-8")
    except FileNotFoundError:
        sys.exit("❌ git is not installed or not on PATH.")
    if res.returncode:
        sys.exit(f"❌ git log failed: {res.stderr.strip()}")

    commits = [c.strip("\n").split("\0", 1) for c in res.stdout.split("\x1e") if c.strip()]
    flagged = []
    for sha, msg in commits:
        if issues := lint(msg, args.conventional):
            flagged.append({"commit": sha, "subject": msg.strip().split("\n")[0], "issues": issues})

    if args.json:
        print(json.dumps(flagged, indent=2, ensure_ascii=False))
    elif not flagged:
        print(f"✅ All {len(commits)} commit messages look good.")
    else:
        print(f"📝 {len(flagged)} of {len(commits)} commits have message issues\n")
        for f in flagged:
            print(f"{f['commit']}  {f['subject'][:60]}")
            for i in f["issues"]:
                print(f"         - {i}")
    sys.exit(1 if flagged else 0)


if __name__ == "__main__":
    main()
