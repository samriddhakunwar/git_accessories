"""Quick checks for git_branches.classify, git_authors.parse_log and git_bigfiles.parse_batch/human.
Run: python test_git_repo_tools.py"""
from git_authors import parse_log
from git_bigfiles import human, parse_batch
from git_branches import classify

# git_branches
now = 100 * 86400
rows = classify([("main", now, ""), ("done", now, ""), ("orphan", now, "[gone]"),
                 ("old", now - 120 * 86400, ""), ("fresh", now - 86400, "[ahead 1]")],
                merged={"main", "done"}, now=now, days=90, skip={"main"})
assert [(r["branch"], r["reason"]) for r in rows] == [("done", "merged"), ("orphan", "upstream deleted"),
                                                     ("old", "stale (120d)")]

# git_authors
log = "\x1eAlice\n\n3\t1\ta.py\n-\t-\tlogo.png\n\x1eBob\n\n10\t0\tb.py\n\x1eAlice\n\n2\t2\ta.py\n"
assert parse_log(log) == {"Alice": {"commits": 2, "added": 5, "removed": 3},
                          "Bob": {"commits": 1, "added": 10, "removed": 0}}

# git_bigfiles
batch = "commit 250 \ntree 90 \nblob 5000 big file.bin\nblob 9000 big file.bin\nblob 12 a.py\n"
assert parse_batch(batch) == {"big file.bin": 9000, "a.py": 12}
assert (human(12), human(2048), human(5 * 1024 ** 3)) == ("12 B", "2.0 KB", "5.0 GB")
print("ok")
