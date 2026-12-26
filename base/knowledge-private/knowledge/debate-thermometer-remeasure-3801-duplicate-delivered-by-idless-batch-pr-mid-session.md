# Debate Thermometer 3801 (Meet opnieuw): the feature was merged mid-session by an ID-less batch PR

**Date:** 2026-09-20 | **Board:** JengoWork 73 | **Level:** 2 (process gap + verification pattern)

## What happened
Task 3801 arrived as a plain `todo`: 0 comments, `gh pr list --search 3801` empty, no worktree. I opened draft PR #3 and implemented the whole re-measure feature (~250 lines, 32 tests). About 3 minutes after I started, the owner merged PR #4 "Board 73 batch: i18n, per-taal analyses, tags/facets, admin-advies, her-meting, ..." (commit 1791ef3, no task IDs anywhere). It implements the same feature under different names (`/remeasure`, `reanalyze_comments`, `archive_to_history`, `add_request(remeasure=)`, `measured_at_gesprek/debat`). Every ID-keyed check in the TODO prompt (comment scan, `--search <id>`, worktree grep, merged-PR ID sweep) had correctly said "untouched" at start time.

## How it surfaced
Not through a check: the deployed folder `C:\deployed\debate-thermometer\data\reports` held `<id>.nl.json` files (a layout master did not have), and its `app.py` differed from master. Re-fetching master then showed the batch.

## Lessons
1. **A batch/omnibus PR from the owner carries no task IDs but ships several board tasks at once.** ID searches cannot find it. Before the first Edit AND before finalizing, `git fetch` the base branch and read `git log <base> -8` + `gh pr list --state merged --limit 5`; grep the recent merge titles for the task's topic words (here "her-meting" was literally in the PR title).
2. **The deployed folder is a truth source for "what is live"**: if its file layout or code differs from the base branch, something newer than your checkout is (or is about to be) on the base branch. Diff it against your worktree before building on it.
3. **When a duplicate is found mid-session, don't just close the PR.** Verify the merged implementation against the task's acceptance list with a real run (here: real yt-dlp + Claude on a *copy* of a live report, isolated server on a private port, Playwright). That found a real gap: a comments-only re-measure re-translated the unchanged gesprek into the other language (extra Claude call, silently reworded text). Repurpose the open PR to the narrow fix + tests, merge (not rebase) master into the branch, and prove the tests catch the gap by running them on unfixed master (3 fail there, 20 pass).
4. **`git fetch` in the base repo writes FETCH_HEAD only for that worktree.** `git merge FETCH_HEAD` in another worktree fails silently-ish; use the commit SHA.
5. Windows: a Playwright script printing emoji dies with `UnicodeEncodeError` under cp1252; run with `PYTHONIOENCODING=utf-8 PYTHONUTF8=1`.
6. Sibling PRs #1 (tags, 3803) and #2 (sorting, 3802) on the same repo are superseded by the same batch; flagged in the PR body for the owner, not closed by me.

## Reuse
Translation reuse rule: an existing translated section may be carried over only when `translation.sourceHash == source_hash(previous canonical)`; otherwise translate again. Live data check: 8/8 EN translations were in sync.

Related: [[debate-thermometer-topic-tags-3803-implementation-pr-access-llm-dedup-lessons]], [[debate-thermometer-og-share-refinement-3795-https-scheme-webp-thumbnail-two-analyses]].
