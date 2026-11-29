"""
git_starred.py — Your Stars, Organized

Fetches every repository you've starred and shows which languages you star most,
plus the most popular repos in your stars. Read-only.

Usage:
    python git_starred.py                 # language breakdown + top repos
    python git_starred.py --lang Python   # list your starred Python repos
    python git_starred.py --json          # full list as JSON, for piping
"""
import argparse
import json
import sys
from collections import Counter

from git_langs import BAR_WIDTH, TOKEN, USERNAME, api_request


def get_starred(username):
    stars, page = [], 1
    while True:
        data = api_request(f"https://api.github.com/users/{username}/starred?per_page=100&page={page}")
        if data is None:
            sys.exit(f"❌ GitHub user '{username}' not found.")
        if not data:
            return stars
        stars += [{"repo": r["full_name"], "language": r["language"] or "None", "stars": r["stargazers_count"],
                   "description": r["description"] or "", "url": r["html_url"]} for r in data]
        page += 1


def main():
    parser = argparse.ArgumentParser(description="Summarize the repositories you've starred on GitHub.")
    parser.add_argument("--lang", help="list starred repos in this language (case-insensitive)")
    parser.add_argument("--top", type=int, default=10, help="languages / repos to show (default: 10)")
    parser.add_argument("--json", action="store_true", help="print starred repos as JSON")
    args = parser.parse_args()

    if not USERNAME:
        sys.exit("❌ GITHUB_USERNAME is not set. Add it to your .env file.")
    if not TOKEN:
        print("⚠️  No GITHUB_TOKEN set — unauthenticated requests are limited to 60/hour.\n",
              file=sys.stderr if args.json else sys.stdout)

    stars = get_starred(USERNAME)
    if args.lang:
        stars = [s for s in stars if s["language"].lower() == args.lang.lower()]
    if args.json:
        print(json.dumps(stars, indent=2, ensure_ascii=False))
        return
    if not stars:
        print(f"No starred repos{' in ' + args.lang if args.lang else ''} for {USERNAME}.")
        return

    by_stars = sorted(stars, key=lambda s: -s["stars"])
    if args.lang:
        print(f"⭐ {USERNAME}'s starred {args.lang} repos ({len(stars)})\n")
        for s in by_stars:
            print(f"{s['stars']:>7,}  {s['repo']}  {s['description'][:60]}")
        return

    langs = Counter(s["language"] for s in stars).most_common(args.top)
    width = max(len(lang) for lang, _ in langs)
    print(f"⭐ {USERNAME} has starred {len(stars)} repos\n\nBy language:")
    for lang, n in langs:
        filled = round(n / langs[0][1] * BAR_WIDTH)
        print(f"   {lang:<{width}}  {'█' * filled}{'░' * (BAR_WIDTH - filled)}  {n}")
    print("\nMost popular in your stars:")
    for s in by_stars[:args.top]:
        print(f"   {s['stars']:>7,}  {s['repo']}")


if __name__ == "__main__":
    main()
