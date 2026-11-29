"""
git_recent.py — Recent Activity Feed

Prints your recent public GitHub activity (pushes, PRs, issues, stars, releases...)
as a compact feed, newest first. GitHub keeps up to 300 events from the last 90 days.
Read-only.

Usage:
    python git_recent.py              # last 30 events
    python git_recent.py --limit 100  # more events (max 300)
    python git_recent.py --json       # events as JSON, for piping
"""
import argparse
import json
import sys
from datetime import datetime, timezone

from git_langs import TOKEN, USERNAME, api_request

ICONS = {"PushEvent": "⬆️", "PullRequestEvent": "🔀", "IssuesEvent": "🐛", "IssueCommentEvent": "💬",
         "WatchEvent": "⭐", "ForkEvent": "🍴", "CreateEvent": "✨", "DeleteEvent": "🗑️",
         "ReleaseEvent": "🏷️", "PullRequestReviewEvent": "👀", "PublicEvent": "🌍"}


def describe(event):
    """One-line human description of a GitHub event."""
    t, p, repo = event["type"], event.get("payload", {}), event["repo"]["name"]
    if t == "PushEvent":
        branch = p.get("ref", "").removeprefix("refs/heads/")
        n = p.get("size")  # GitHub may omit commit counts from push payloads
        return f"pushed {n} commit{'s' * (n != 1)} to {repo}:{branch}" if n else f"pushed to {repo}:{branch}"
    if t == "PullRequestEvent":
        merged = p.get("action") == "closed" and p.get("pull_request", {}).get("merged")
        return f"{'merged' if merged else p.get('action')} PR {repo}#{p.get('number')}"
    if t == "IssuesEvent":
        return f"{p.get('action')} issue {repo}#{p['issue']['number']}"
    if t == "IssueCommentEvent":
        return f"commented on {repo}#{p['issue']['number']}"
    if t == "PullRequestReviewEvent":
        return f"reviewed {repo}#{p['pull_request']['number']}"
    if t == "WatchEvent":
        return f"starred {repo}"
    if t == "ForkEvent":
        return f"forked {repo}"
    if t in ("CreateEvent", "DeleteEvent"):
        verb = "created" if t == "CreateEvent" else "deleted"
        ref = f" {p['ref']}" if p.get("ref") else ""
        return f"{verb} {p.get('ref_type')}{ref} in {repo}"
    if t == "ReleaseEvent":
        return f"released {p['release']['tag_name']} of {repo}"
    if t == "PublicEvent":
        return f"made {repo} public"
    return f"{t.removesuffix('Event')} on {repo}"


def ago(ts, now):
    s = int((now - datetime.fromisoformat(ts.replace("Z", "+00:00"))).total_seconds())
    for unit, size in (("d", 86400), ("h", 3600), ("m", 60)):
        if s >= size:
            return f"{s // size}{unit}"
    return "now"


def main():
    parser = argparse.ArgumentParser(description="Show your recent public GitHub activity.")
    parser.add_argument("--limit", type=int, default=30, help="number of events to show (max 300)")
    parser.add_argument("--json", action="store_true", help="print events as JSON")
    args = parser.parse_args()

    if not USERNAME:
        sys.exit("❌ GITHUB_USERNAME is not set. Add it to your .env file.")
    if not TOKEN:
        print("⚠️  No GITHUB_TOKEN set — unauthenticated requests are limited to 60/hour.\n",
              file=sys.stderr if args.json else sys.stdout)

    events, page = [], 1
    while len(events) < min(args.limit, 300):
        data = api_request(f"https://api.github.com/users/{USERNAME}/events/public?per_page=100&page={page}")
        if data is None:
            sys.exit(f"❌ GitHub user '{USERNAME}' not found.")
        events += data
        if len(data) < 100:
            break
        page += 1
    events = events[:args.limit]

    now = datetime.now(timezone.utc)
    rows = [{"when": e["created_at"], "type": e["type"], "repo": e["repo"]["name"], "text": describe(e)} for e in events]
    if args.json:
        print(json.dumps(rows, indent=2, ensure_ascii=False))
        return
    if not rows:
        print(f"😴 No public activity for {USERNAME} in the last 90 days.")
        return
    print(f"📰 Recent activity for {USERNAME}\n")
    for r in rows:
        print(f"{ago(r['when'], now):>4}  {ICONS.get(r['type'], '•')}  {r['text']}")


if __name__ == "__main__":
    main()
