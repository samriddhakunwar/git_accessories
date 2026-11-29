# 🛠️ git_accessories

A collection of lightweight Python utilities for fetching and analyzing your GitHub activity.

## 📦 Current Tools

### `git_card.py` — Commit Counter

Fetches all your public GitHub repositories (forks skipped by default) and counts the **commits you authored over the last 12 months** across all of them, plus your most active repos.

**Example output:**
```
Checking portfolio...
Checking git_accessories...
Checking hospital-management...

🔥 Total commits in last 12 months: 342

🏆 Most active repos:
   git_accessories        181  (53%)
   portfolio              102  (30%)
   hospital-management     59  (17%)
```

**Flags:**

| Flag | Description |
|------|-------------|
| `--months N` | Lookback window in months (default: 12). |
| `--top N` | Repos to show in the breakdown (default: 5, `0` hides it). |
| `--include-forks` | Include forked repositories (skipped by default). |

### `git_langs.py` — Language Breakdown

Fetches all your public GitHub repositories (forks skipped by default), sums the **bytes of code per language** across them, and prints a sorted bar chart of your top languages.

**Example output:**
```
Checking portfolio...
Checking git_accessories...
Checking hospital-management...

📊 Language breakdown across 12 repos:

Python       ████████████░░░░░░░░░░░░░  48.2%
JavaScript   █████░░░░░░░░░░░░░░░░░░░░  21.7%
HTML         ███░░░░░░░░░░░░░░░░░░░░░░  13.1%
CSS          ██░░░░░░░░░░░░░░░░░░░░░░░   9.4%
Other        ██░░░░░░░░░░░░░░░░░░░░░░░   7.6%
```

**Flags:**

| Flag | Description |
|------|-------------|
| `--top N` | Number of languages to show (default: 8). The rest are grouped into "Other". |
| `--include-forks` | Include forked repositories (skipped by default). |
| `--json` | Print every language with its bytes and percent as JSON (progress lines go to stderr, so stdout stays pipeable). |

### `git_hours.py` — Coding Hours Heatmap

Fetches every commit you authored in your public repositories over the last 12 months, converts the timestamps to **your timezone**, and prints a **weekday × hour heatmap** of when you code, plus a short summary.

> This tool makes one request per 100 commits per repo — a `GITHUB_TOKEN` is strongly recommended.

**Example output:**
```
Checking portfolio...
Checking git_accessories...

🕒 Commit heatmap (last 12 months, Asia/Kathmandu)

      00 03 06 09 12 15 18 21
Mon   ░▓░░  ░    ░░░ ░░▓▒█▓▓▒▒
Tue   ▓▒░░░░       ▒░▒░▒██▓▒░▒
Wed    ░     ░ ░░░░▒░░▓░░▒▒░▒▓
Thu   ░█░        ░░░░░░▒▒░▒▓▓░
Fri   ▒░░         ░ ░▒█▒▓█▒▓▓▒
Sat   ░░░░░      ░░▒░▒▒▓▓▒▓▒░░
Sun   ▒▒░         ░▓▓▒▒▓▓░▓░░░

📈 342 commits analyzed
⏰ Peak hour: 20:00–21:00 (33 commits)
📅 Busiest day: Monday (56 commits)
🦉 Night owl score: 28% of commits between 22:00 and 04:00
```

Each column is one hour; shades (` ░▒▓█`) are scaled to your busiest cell.

**Flags:**

| Flag | Description |
|------|-------------|
| `--tz NAME` | IANA timezone, e.g. `Asia/Kathmandu` (default: system timezone). On Windows, run `pip install tzdata` if valid names aren't recognized. |
| `--months N` | Lookback window in months (default: 12). |
| `--include-forks` | Include forked repositories (skipped by default). |

### `git_streak.py` — Contribution Streak Tracker

Fetches your GitHub **contribution calendar** via the GraphQL API and shows your **current streak**, **longest streak**, total contributions, active days, best day, and a strip of the last 30 days.

> 🔑 **This tool requires a token.** GitHub's GraphQL API does not accept unauthenticated requests. A classic token with the `read:user` scope is enough.

If you haven't contributed yet today, your streak isn't broken: it is counted up to yesterday and marked "(today not counted yet)".

**Example output:**
```
🔥 Contribution streaks for samriddhakunwar

Current streak:   12 days  (Oct 13 → Oct 24)
Longest streak:   27 days  (Mar 02 → Mar 28, 2026)
Total (1 year):   1,284 contributions
Active days:      231 / 365  (63%)
Best day:         Jun 14, 2026 — 41 contributions

Last 30 days:
░▒▓█▓▒ ░▒▓▓█▒░░▒▓▓█▓▒░▒▓█▓▒░
```

Shades (` ░▒▓█`) in the 30-day strip are scaled to your busiest day in that window.

**Flags:**

| Flag | Description |
|------|-------------|
| `--years N` | Years to look back (default: 1). Makes one GraphQL query per year. |
| `--tz NAME` | IANA timezone used to decide "today", e.g. `Asia/Kathmandu` (default: system timezone). |

### `git_audit.py` — Repo Health Audit

Checks each of your public repositories for common gaps and gives it a **health score out of 100**. Forks and archived repos are skipped by default. **Read-only:** it never modifies a repo.

| Check | Penalty |
|-------|---------|
| Empty repo (size 0) | −50 |
| No README | −25 |
| No description | −20 |
| No license | −15 |
| Stale (not pushed in 6+ months) | −15 |
| No topics | −10 |
| No homepage (only for website-like repos: HTML/CSS/JS/TS, or "portfolio"/"site"/"web" in the name) | −10 |

The weights live in the `WEIGHTS` dict at the top of `git_audit.py`, so you can tweak them. If the README check fails for a reason other than "not found", it shows as "README unknown" and costs no points.

**Example output:**
```
Checking old-calculator...
Checking hospital-management...
Checking portfolio...
Checking git_accessories...

🩺 Repo health audit for samriddhakunwar (4 repos)

Score  Repo                   Issues
 25    old-calculator         stale (2y), no README, no description, no license
 75    hospital-management    no license, no topics
 80    portfolio              no topics, no homepage
100    git_accessories        ✓ all good

📋 Summary
   Average health:   70 / 100
   Missing README:   1 repo
   Missing license:  2 repos
   Stale (>6 mo):    1 repo

💡 Quick win: add a license to 2 repos for +15 each
```

**Flags:**

| Flag | Description |
|------|-------------|
| `--stale-months N` | Flag repos not pushed in N months (default: 6). |
| `--min-score N` | Only show repos scoring below N. |
| `--json` | Print full results as JSON instead of the table (progress lines go to stderr, so stdout stays pipeable). |
| `--include-forks` | Include forked repositories (skipped by default). |
| `--include-archived` | Include archived repositories (skipped by default). |

### `git_banner.py` — Profile Stats SVG Card

Generates a self-contained **SVG stats card** for your profile README: total stars, total forks, public repos (non-fork), followers, most starred repo, and a stacked bar of your **top 5 languages**. With a `GITHUB_TOKEN`, it also shows **contributions in the last year** and your **current streak**. Without a token, those two are left off and a note is printed.

The card uses only inline shapes and a system font stack (no external fonts, scripts or images, which GitHub strips), plus a subtle CSS fade-in. Any stat that fails to fetch is left off the card instead of crashing the run.

**Example output:**
```
Checking portfolio...
Checking git_accessories...
Checking hospital-management...

✅ Saved banner.svg (dark theme)

Add this to your profile README:
![My GitHub stats](./banner.svg)
```

**Embed it:**
```markdown
![My GitHub stats](./banner.svg)
```

**Flags:**

| Flag | Description |
|------|-------------|
| `--output PATH` | Output file (default: `banner.svg`). |
| `--theme dark\|light` | Color theme (default: `dark`, matching GitHub dark). Colors live in the `THEMES` dict at the top of the file. |
| `--no-animation` | Disable the fade-in animation. |

**Auto-update with GitHub Actions:** `.github/workflows/update-banner.yml` regenerates `banner.svg` daily (or on demand from the Actions tab via *Run workflow*) and commits it only if it changed. It uses the built-in `GITHUB_TOKEN` with `contents: write`, so no setup is needed for the basic card. For `./banner.svg` to resolve in your profile README, the script and workflow must live in your profile repo (`<username>/<username>`). Otherwise, embed the file's raw URL.

> 🔑 **Contributions and streak in Actions:** the built-in Actions token can't read your GraphQL contribution calendar. To include them, create a personal access token (classic, `read:user` scope) and add it as a repository secret named **`GH_PAT`** (repo → Settings → Secrets and variables → Actions → New repository secret). The workflow automatically uses `GH_PAT` as `GITHUB_TOKEN` when it exists.

### `git_followers.py` — Follower Tracker

Fetches your **followers** and **following** lists, compares them with a snapshot saved on the previous run, and reports **new followers**, **unfollowers**, people you follow who **don't follow you back**, and **fans** you don't follow back. Each run is also appended to a history log, so you can see your follower growth over time.

**Read-only:** it never follows or unfollows anyone.

**Example output:**
```
👥 Follower report for samriddhakunwar
   Last checked: Oct 18, 2026 (7 days ago)

Followers: 128 (+4)   Following: 96

🎉 New followers (5)
   + alice-dev
   + bob123
   ...

👋 Unfollowed you (1)
   - charlie99

🔁 You follow, they don't follow back (12)
   dave-codes, eve.js, ...and 2 more  (use --show-all to list everyone)

💜 Fans you don't follow back (44)
   ...
```

On the first run there's nothing to compare yet, so it prints your current counts, saves a snapshot, and shows changes from the next run onward.

**History (`--history`):**
```
📈 Follower history for samriddhakunwar (last 3 runs)

Date           Followers  Trend  Following  +New  -Lost
Oct 11, 2026         120      —         95     0      0
Oct 18, 2026         124     +4         96     5      1
Oct 25, 2026         128     +4         96     5      1
```

**Flags:**

| Flag | Description |
|------|-------------|
| `--snapshot PATH` | Snapshot file (default: `.followers_snapshot.json`). |
| `--history` | Print the last 10 runs with the follower trend, then exit (no API calls). |
| `--show-all` | List every name in every section (default: first 10, then "...and N more"). |
| `--json` | Print the full report as JSON (warnings go to stderr, so stdout stays pipeable). |

**Local files:** the snapshot (`.followers_snapshot.json`) and the history log (`.followers_history.json`) are written to the current directory. They only hold public usernames, but they're personal data about other people, so both are in `.gitignore`. The snapshot is written atomically, and it's never overwritten with partial data: if a fetch fails partway, the run exits with an error so the next run can't report false unfollows. If the snapshot is corrupted or belongs to a different user, you get a warning and the run is treated as a first run.

> ⚠️ **Known limitation:** the snapshot stores only usernames, so a user who renames their account shows up as one unfollow plus one new follower.

> 💡 **Tip:** it works best on a schedule (e.g. weekly), so each report covers a meaningful window and `--history` shows a steady trend.

### `git_inbox.py` — Open Issues & PRs Inbox

Lists every **open issue and pull request** across the repositories you own, **oldest first**, with how long each has been open. It uses GitHub's search API, so it's one request per 100 items instead of one per repo. **Read-only.**

**Example output:**
```
📬 Open items in samriddhakunwar's repos

🔀 Pull requests (1)
     29d  portfolio#7         Fix mobile nav  (@alice-dev)

🐛 Issues (2)
     64d  git_accessories#3   Support GitLab  (@bob123)
      3d  portfolio#9         Typo on About page  (@charlie99)

⏳ Oldest: git_accessories#3, open 64 days — https://github.com/samriddhakunwar/git_accessories/issues/3
```

**Flags:**

| Flag | Description |
|------|-------------|
| `--prs` / `--issues` | Show only pull requests or only issues. |
| `--min-age N` | Only show items open for at least N days. |
| `--json` | Print the list as JSON (warnings go to stderr, so stdout stays pipeable). |

> GitHub search returns at most 1,000 results, so the inbox is capped there. Without a token, search is limited to 10 requests/minute.

### `git_releases.py` — Unreleased Changes

For each of your public repositories that has a release, shows the **latest release**, how long ago it was published and **how many commits the default branch is ahead of it**, sorted so the repos most overdue for a release come first. Forks and empty repos are skipped. **Read-only.**

**Example output:**
```
Checking portfolio...
Checking git_accessories...

🏷️  Releases for samriddhakunwar (2 of 12 repos have one)

Repo             Latest  Released  Unreleased
git_accessories  v1.2     45d ago  14
portfolio        v2.0      9d ago  ✓ up to date

💡 1 repo with unreleased commits — git_accessories leads with 14.
```

"Latest" is GitHub's latest release (drafts and pre-releases are ignored). `?` means the release's tag couldn't be compared with the default branch (e.g. the tag was deleted).

**Flags:**

| Flag | Description |
|------|-------------|
| `--include-forks` | Include forked repositories (skipped by default). |
| `--json` | Print results as JSON (progress lines go to stderr, so stdout stays pipeable). |

### `git_recent.py` — Recent Activity Feed

Prints your recent **public GitHub activity** (pushes, PRs, issues, comments, stars, forks, releases...) as a compact feed, newest first. GitHub keeps up to 300 events from the last 90 days. **Read-only.**

**Example output:**
```
📰 Recent activity for samriddhakunwar

  2h  ⬆️  pushed to samriddhakunwar/git_accessories:main
  1d  🔀  merged PR samriddhakunwar/portfolio#7
  3d  ⭐  starred psf/requests
  5d  🏷️  released v1.2 of samriddhakunwar/git_accessories
```

**Flags:**

| Flag | Description |
|------|-------------|
| `--limit N` | Number of events to show (default: 30, max 300). |
| `--json` | Print events as JSON (warnings go to stderr, so stdout stays pipeable). |

### `git_starred.py` — Your Stars, Organized

Fetches every repository **you've starred** and shows which languages you star most, plus the most popular repos among your stars. **Read-only.**

**Example output:**
```
⭐ samriddhakunwar has starred 84 repos

By language:
   Python      █████████████████████████  31
   TypeScript  ████████████░░░░░░░░░░░░░  15
   Go          ██████░░░░░░░░░░░░░░░░░░░   8

Most popular in your stars:
   231,402  freeCodeCamp/freeCodeCamp
    52,118  psf/requests
```

**Flags:**

| Flag | Description |
|------|-------------|
| `--lang NAME` | List your starred repos in one language (case-insensitive), most stars first. |
| `--top N` | Languages and repos to show (default: 10). |
| `--json` | Print the starred repos as JSON. |

### `git_local.py` — Local Repos Check-up

Scans a folder on **your machine** for git repositories and lists the ones that need attention: **uncommitted changes, unpushed or unpulled commits, stashes, no upstream branch,** or an **upstream that was deleted**. It runs `git` locally, so no token or API calls. It never fetches, so ahead/behind is as of your last `git fetch`. Hidden folders, `node_modules`, `venv`, `dist` and `build` are skipped. Exits `1` if any repo needs attention.

**Example output:**
```
🗂️  13 repos under D:\projects, 4 need attention

⚠️  git_accessories      main    2 uncommitted, 3 unpushed
⚠️  internsathi_project  main    1 unpushed
⚠️  portfolio-website    master  83 uncommitted, no upstream
⚠️  pandu                main    1 stash
```

**Flags:**

| Flag | Description |
|------|-------------|
| `ROOT` | Folder to scan (default: current folder). |
| `--depth N` | Max folder depth to search (default: 3). |
| `--all` | Also list clean repos. |
| `--json` | Print results as JSON. |

### `git_msglint.py` — Commit Message Linter

Checks the **commit messages** of a local repo for common problems: subjects over 72 or under 10 characters, a trailing period, no blank line between subject and body, leftover `fixup!`/`squash!`/WIP commits and, with `--conventional`, the [Conventional Commits](https://www.conventionalcommits.org) format. Merge commits are skipped. No token needed. Exits `1` if anything is flagged, so it can gate CI.

**Example output:**
```
📝 2 of 30 commits have message issues

36e16aa  fixed
         - subject too short to be useful
         - not a Conventional Commit (type(scope): subject)
a6e90ce  added new git tool
         - not a Conventional Commit (type(scope): subject)
```

**Flags:**

| Flag | Description |
|------|-------------|
| `PATH` | Repo to check (default: current folder). |
| `-n N` | Number of recent commits to check (default: 50). |
| `--range A..B` | Check a revision range instead, e.g. `origin/main..HEAD` for just your branch. |
| `--conventional` | Require the Conventional Commits format. |
| `--json` | Print flagged commits as JSON. |

### `git_stars.py` — Repo Leaderboard

Ranks your public repositories by **stars, forks or open issues** and prints the totals, so you can see which projects people actually use. Forks are skipped by default. **Read-only.**

**Example output:**
```
🏆 samriddhakunwar's repos by stars

  #  Repo                     Stars  Forks  Issues
  1  MonkeyPoseWithOpenCV         2      0       0
  2  windowsXpPortfolio           2      0       0
  3  Cat_assistant                1      0       0
     ...and 34 more (use --top 0 to list all)

📊 Totals across 39 repos: ⭐ 8  🍴 0  🐛 0 open issues/PRs
💡 33 repos with no stars yet — a README and topics help people find them.
```

**Flags:**

| Flag | Description |
|------|-------------|
| `--sort stars\|forks\|issues` | Ranking column (default: `stars`). |
| `--top N` | Repos to show (default: 15, `0` = all). |
| `--include-forks` | Include forked repositories (skipped by default). |
| `--json` | Print the full ranking as JSON. |

### `git_branches.py` — Branch Cleanup Helper

Lists the **local branches** of a repo that can probably go: **already merged** into the base branch, **upstream deleted** on the remote, or **no commits in 90 days**. The base is origin's default branch, falling back to `main`/`master`. The current branch and the base are never listed. **It never deletes anything:** it prints the commands for you to run, `-d` for merged branches and `-D` (check first) for the rest. No token needed.

> Run `git fetch --prune` first so deleted upstreams show up as "upstream deleted".

**Example output:**
```
🌿 3 of 7 branches could be cleaned up (base: main)

   feat/git-banner  merged
   fix/old-typo     upstream deleted
   experiment       stale (143d)

🧹 Safe to delete (already merged):
   git branch -d feat/git-banner

⚠️  Not merged into main, check before deleting with -D:
   git branch -D fix/old-typo experiment
```

**Flags:**

| Flag | Description |
|------|-------------|
| `PATH` | Repo to check (default: current folder). |
| `--base NAME` | Base branch to compare against. |
| `--days N` | Days without commits before a branch counts as stale (default: 90). |
| `--json` | Print results as JSON. |

### `git_authors.py` — Contributor Leaderboard

Shows who wrote a local repo: **commits, lines added and lines removed per author**, with each author's share of commits. It honors `.mailmap`, so you can merge an author's duplicate names. Merge commits are skipped. No token needed.

**Example output:**
```
👥 3 contributors, 43 commits

   Author               Commits   Share     Added   Removed
   github-actions[bot]       26   60.5%       +83       -61
   Samriddha kunwar          14   32.6%     +2222       -78
   samriddha                  3    7.0%      +163        -0
```

**Flags:**

| Flag | Description |
|------|-------------|
| `PATH` | Repo to check (default: current folder). |
| `--since DATE` | Only commits after this date, e.g. `2026-01-01` or `"6 months ago"`. |
| `--top N` | Authors to show (default: 10, `0` = all). |
| `--json` | Print results as JSON. |

### `git_bigfiles.py` — Biggest Files in History

Finds the **largest files ever committed** to a local repo, across all branches and tags, and marks the ones **already deleted from HEAD**. Those still make every clone bigger, and only a history rewrite (e.g. [`git filter-repo`](https://github.com/newren/git-filter-repo)) removes them. **Read-only.** No token needed.

**Example output:**
```
📦 Largest files in the history of .

     48.2 MB  data/raw_dump.csv  🗑️ deleted, still in history
      1.3 MB  assets/hero.png
     21.1 KB  README.md

💡 1 of these is deleted but still in every clone (48.2 MB). git filter-repo can purge them (rewrites history).
```

**Flags:**

| Flag | Description |
|------|-------------|
| `PATH` | Repo to check (default: current folder). |
| `--top N` | Files to show (default: 10). |
| `--min-kb N` | Only files of at least N KB. |
| `--json` | Print results as JSON. |

---

## 🚀 Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/samriddhakunwar/git_accessories.git
cd git_accessories
```

### 2. Install dependencies

```bash
pip install requests python-dotenv
```

### 3. Set up your environment

Create a `.env` file in the project root:

```env
GITHUB_USERNAME="your_github_username"
GITHUB_TOKEN="ghp_your_personal_access_token"
```

> **How to get a token:** GitHub → Settings → Developer settings → Personal access tokens → Generate new token (classic) → check `repo` scope (`git_streak.py` additionally needs `read:user`).
>
> The token is optional but **strongly recommended** — without it, GitHub's API rate limit is only 60 requests/hour, which won't be enough for users with many repositories.
>
> **`git_streak.py` requires the token** (GitHub's GraphQL API rejects unauthenticated requests) and needs the `read:user` scope.

### 4. Run

```bash
python git_card.py                     # or: --months 3 --top 10
python git_langs.py                    # or: --top 5 --include-forks, --json
python git_hours.py                    # or: --tz Asia/Kathmandu --months 6
python git_streak.py                   # or: --years 3 --tz Asia/Kathmandu (requires token)
python git_audit.py                    # or: --min-score 80, --json > audit.json
python git_banner.py                   # or: --theme light --output card.svg --no-animation
python git_followers.py                # or: --show-all, --history, --json
python git_inbox.py                    # or: --prs, --min-age 30, --json
python git_releases.py                 # or: --include-forks, --json
python git_recent.py                   # or: --limit 100, --json
python git_starred.py                  # or: --lang Python, --json
python git_local.py D:/projects        # or: --all, --depth 5 (no token needed)
python git_msglint.py                  # or: --range origin/main..HEAD --conventional (no token needed)
python git_stars.py                    # or: --sort forks, --top 0, --json
python git_branches.py                 # or: --base develop --days 30 (no token needed)
python git_authors.py                  # or: --since "6 months ago" (no token needed)
python git_bigfiles.py                 # or: --top 25 --min-kb 500 (no token needed)
```

---

## 🔒 Security

- **Never commit your `.env` file.** It is already listed in `.gitignore`.
- Do not hardcode tokens directly in source files — always use environment variables.

---

## 📁 Project Structure

```
git_accessories/
├── git_card.py      # Counts total commits in the last 12 months
├── git_langs.py     # Language breakdown across your repos
├── git_hours.py     # Weekday x hour commit heatmap
├── git_streak.py    # Current/longest contribution streaks
├── git_audit.py     # Repo health scores and quick wins
├── git_banner.py    # Profile stats SVG card generator
├── test_git_banner.py  # Layout self-check for git_banner.py (fake data)
├── git_followers.py # Follower tracker (new followers, unfollowers, fans)
├── test_git_followers.py  # Checks for git_followers.diff_snapshots
├── git_inbox.py     # Open issues and PRs across your repos
├── test_git_inbox.py  # Checks for git_inbox.simplify
├── git_releases.py  # Commits since each repo's latest release
├── git_recent.py    # Recent public activity feed
├── git_starred.py   # Repos you've starred, by language
├── git_local.py     # Local repos with uncommitted/unpushed work
├── git_msglint.py   # Commit message linter
├── test_git_new_tools.py  # Checks for git_recent, git_local and git_msglint
├── git_stars.py     # Repo leaderboard by stars, forks or issues
├── git_branches.py  # Merged, orphaned and stale local branches
├── git_authors.py   # Contributor leaderboard for a repo
├── git_bigfiles.py  # Largest files in a repo's history
├── test_git_repo_tools.py  # Checks for git_branches, git_authors and git_bigfiles
├── banner.svg       # Generated stats card (updated by the workflow)
├── .github/
│   └── workflows/
│       ├── update-banner.yml  # Daily banner.svg regeneration
│       └── tests.yml          # Runs test_*.py on every push and PR
├── .env             # Local secrets (gitignored)
├── .gitignore
└── README.md
```

---

## 🤝 Contributing

Pull requests are welcome! Run the offline checks before opening one (`for t in test_*.py; do python "$t"; done`); the **Tests** workflow runs them on every push and PR. If you have ideas for more GitHub utility scripts to add to this collection, feel free to open an issue or PR.

---

## 📄 License

MIT
