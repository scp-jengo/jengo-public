# origin/main of jengo-knowledge-private gutted to 3 files by a routine log commit (restored forward)

Task 5993 wrap-up, 2026-10-21. Found while preparing a normal end-of-session log push.

## What happened
- Commit `3f5c9527` (18:05:27Z, the task 6081 wrap-up, message "routine execute misfire, reflection, session event, counter") has a tree of exactly 3 files: `events/session.jsonl`, `logs/reflection.log.md`, `logs/session-counter.txt`.
- `git diff --shortstat 42dbb119 3f5c9527`: 8664 files changed, 3 insertions, 1,179,729 deletions. 42dbb119 (18:00Z) was the last good tree (8664 files: knowledge/, insights/, protocols, ...).
- The next log commit `0b836da8` (task 6221, 18:05:47Z) was built on top, so main stayed gutted. Nothing was lost (history intact, origin/master and the shared local clone have their own copies), but any session cloning main saw no `insights/` and no `knowledge/`.
- How it surfaced: a fresh sparse clone listed `git ls-tree -r --name-only HEAD` = 3 files, and `insights/insights.jsonl` did not exist.

## Cause (inferred from the shape of the commit)
The documented scratch-clone recipe starts with `git clone --filter=blob:none --no-checkout`. A `--no-checkout` clone has an EMPTY INDEX. Staging 3 paths and committing then produces a commit whose tree is exactly those 3 paths; `git push origin HEAD:main` is still a fast-forward, so nothing rejects it. The recipe's own step "`reset --hard origin/main` / `git checkout main` before appending" repopulates the index (8664 entries) and prevents it; the `git diff --cached --stat` guard (expect +1 per log) would also have shown 8661 deletions.

## Restore (forward, additive, no force push) - plumbing, no blob download
```
export GIT_INDEX_FILE=<temp path outside the clone>
git read-tree <last-good-commit>
for p in events/session.jsonl logs/reflection.log.md logs/session-counter.txt; do
  git update-index --cacheinfo 100644,$(git rev-parse origin/main:$p),$p; done   # keep the legit new log lines
T=$(git write-tree); unset GIT_INDEX_FILE
C=$(git commit-tree $T -p origin/main -m "restore: ...")
git diff --shortstat origin/main $C      # expect N insertions, 0 deletions
git diff --stat <last-good> $C           # expect only the 3 log files
```
Then `git reset --hard $C` in the scratch clone (sparse patterns for your own paths) and add the session's own lines on top as a second commit.

## Guards to add to every scratch-clone wrap-up
1. After `reset --hard origin/main`: `git ls-files | wc -l` must be in the thousands (8664 on 2026-10-21), never 0 or 3.
2. After staging: `git diff --cached --shortstat` must show only your files, with 0 deletions except the one counter line.
3. Before `git push`: `git ls-tree -r --name-only HEAD | wc -l` must be >= the same count on `origin/main`.

Related: memory `feedback-knowledge-clone-diverged-645-commits-push-via-scratch-clone-never-branch-push` (the recipe whose `--no-checkout` step caused this).
