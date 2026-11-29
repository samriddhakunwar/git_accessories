"""Quick checks for git_recent.describe, git_local.parse_status/problems and git_msglint.lint.
Run: python test_git_new_tools.py"""
from git_local import parse_status, problems
from git_msglint import lint
from git_recent import describe

# git_recent
repo = {"name": "me/portfolio"}
assert describe({"type": "PushEvent", "repo": repo, "payload": {"ref": "refs/heads/main", "size": 3}}) \
    == "pushed 3 commits to me/portfolio:main"
assert describe({"type": "PushEvent", "repo": repo, "payload": {"ref": "refs/heads/dev"}}) == "pushed to me/portfolio:dev"
assert describe({"type": "PullRequestEvent", "repo": repo,
                 "payload": {"action": "closed", "number": 7, "pull_request": {"merged": True}}}) == "merged PR me/portfolio#7"
assert describe({"type": "CreateEvent", "repo": repo, "payload": {"ref_type": "repository", "ref": None}}) \
    == "created repository in me/portfolio"
assert describe({"type": "GollumEvent", "repo": repo}) == "Gollum on me/portfolio"

# git_local
s = parse_status("## main...origin/main [ahead 2, behind 1]\n M a.py\n?? b.txt\n")
assert (s["branch"], s["upstream"], s["ahead"], s["behind"], s["dirty"]) == ("main", "origin/main", 2, 1, 2)
assert problems({**s, "stashes": 1}) == ["2 uncommitted", "2 unpushed", "1 to pull", "1 stash"]
assert problems({**parse_status("## feature\n"), "stashes": 0}) == ["no upstream"]
assert parse_status("## main...origin/main [gone]\n")["gone"]
assert parse_status("## No commits yet on main\n")["branch"] == "main"
assert problems({**parse_status("## main...origin/main\n"), "stashes": 0}) == []

# git_msglint
assert lint("feat: add git_local.py repo scanner", conventional=True) == []
assert lint("Added some stuff.\nmore details") == ["subject ends with a period", "no blank line after subject"]
assert "subject too short to be useful" in lint("fix")
assert "leftover fixup/squash/WIP commit" in lint("fixup! feat: add thing")
assert lint("Add a thing to the place", conventional=True) == ["not a Conventional Commit (type(scope): subject)"]
assert lint("x" * 80)[0].startswith("subject is 80 chars")
print("ok")
