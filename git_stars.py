"""
git_stars.py — Repo Leaderboard

Ranks your public repositories by stars, forks or open issues and prints the
totals, so you can see which projects people actually use. One request per
100 repos. Read-only.

Usage:
    python git_stars.py                  # ranked by stars, forks skipped
    python git_stars.py --sort forks     # ranked by forks (or: issues)
    python git_stars.py --top 0          # every repo
    python git_stars.py --json           # full list as JSON, for piping
"""
import argparse
import json
import sys

from git_langs import TOKEN, USERNAME, get_repos

SORT_KEYS = {"stars": "stargazers_count", "forks": "forks_count", "issues": "open_issues_count"}


def main():
    parser = argparse.ArgumentParser(description="Rank your GitHub repos by stars, forks or open issues.")
    parser.add_argument("--sort", choices=SORT_KEYS, default="stars", help="ranking column (default: stars)")
    parser.add_argument("--top", type=int, default=15, help="repos to show (default: 15, 0 = all)")
    parser.add_argument("--include-forks", action="store_true", help="include forked repos")
    parser.add_argument("--json", action="store_true", help="print the ranking as JSON")
    args = parser.parse_args()

    if not USERNAME:
        sys.exit("❌ GITHUB_USERNAME is not set. Add it to your .env file.")
    if not TOKEN:
        print("⚠️  No GITHUB_TOKEN set — unauthenticated requests are limited to 60/hour.\n",
              file=sys.stderr if args.json else sys.stdout)

    repos = get_repos(USERNAME, args.include_forks)
    rows = sorted(({"repo": r["name"], "stars": r["stargazers_count"], "forks": r["forks_count"],
                    "issues": r["open_issues_count"], "language": r["language"], "url": r["html_url"]}
                   for r in repos), key=lambda r: (-r[args.sort], r["repo"].lower()))

    if args.json:
        print(json.dumps(rows, indent=2, ensure_ascii=False))
        return
    if not rows:
        print(f"{USERNAME} has no public repos yet.")
        return

    shown = rows[:args.top] if args.top else rows
    w = max(len(r["repo"]) for r in shown)
    print(f"🏆 {USERNAME}'s repos by {args.sort}\n")
    print(f"  #  {'Repo':<{w}}  {'Stars':>5}  {'Forks':>5}  {'Issues':>6}")
    for i, r in enumerate(shown, 1):
        print(f"{i:>3}  {r['repo']:<{w}}  {r['stars']:>5}  {r['forks']:>5}  {r['issues']:>6}")
    if len(shown) < len(rows):
        print(f"     ...and {len(rows) - len(shown)} more (use --top 0 to list all)")

    print(f"\n📊 Totals across {len(rows)} repos: ⭐ {sum(r['stars'] for r in rows)}  "
          f"🍴 {sum(r['forks'] for r in rows)}  🐛 {sum(r['issues'] for r in rows)} open issues/PRs")
    unstarred = sum(1 for r in rows if not r["stars"])
    if unstarred:
        print(f"💡 {unstarred} repo{'s' * (unstarred > 1)} with no stars yet — a README and topics help people find them.")


if __name__ == "__main__":
    main()
