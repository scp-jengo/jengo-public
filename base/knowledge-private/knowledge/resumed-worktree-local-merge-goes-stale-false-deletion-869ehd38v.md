---
title: Resumed worktree's local unpushed merge goes stale — new sibling files look deleted
source: task 869ehd38v (a client Insights, PR #961, sidebar search finds Types/Categories)
type: pattern
date_integrated: 2026-08-12
tags: [git, worktree-resume, merge-conflict, review-protocol, a client-platform]
relevance_to_jengo: Orchestration sessions routinely resume a worktree left behind by an
  interrupted prior session. This pattern shows a specific, easy-to-misdiagnose failure mode
  in that resume path — one that looks exactly like a "PR deleted a sibling's files" scope
  bug but is actually just a stale local merge.
---

# Resumed worktree's local unpushed merge goes stale — new sibling files look deleted

## Core Claims

1. A worktree left by an interrupted session can contain a LOCAL merge commit (`git merge
   origin/develop`) that was never pushed. If `origin/develop` moves forward again before
   the resuming session pushes, that local merge is now stale relative to the real remote.
2. `git diff origin/develop..HEAD --stat` in that state can show large, confusing
   **deletions** of files that a *different*, newer sibling PR added to `origin/develop`
   after the stale local merge point — because HEAD simply doesn't have those commits yet,
   not because anything in the branch actually deleted them.
3. `gh pr view --json mergeable` correctly reports `CONFLICTING`/`DIRTY` in this state, but
   that alone doesn't reveal WHY — it can look identical to a genuine semantic conflict.
4. The fix is mechanical and safe: `git fetch origin develop` then `git merge origin/develop
   --no-edit` again, from inside the worktree, on top of the existing local merge. This is
   NOT a `git rebase` (still compliant with the no-rebase rule) — it's just running the same
   merge step a second time against a newer target.

## Key Concepts

- **Stale local merge**: a merge commit that correctly resolved the branch against
  `origin/develop` AT THE TIME IT WAS MADE, but was never pushed, and `origin/develop` has
  since advanced further.
- **False deletion in diff**: `git diff A..B --stat` reports a file as "all deletions" when
  it exists in `A` but not in `B` — this is symmetric with "the file didn't exist yet in B
  at the point B was built," not necessarily "B actively removed it."

## Architecture / Mechanism

Sequence observed on task 869ehd38v:
1. An earlier interrupted session created worktree `a client-platform-869ehd38v`, opened
   PR #961, and merged `origin/develop` locally (commit `31d36f7b`, second parent
   `517f3854`) — but the session ended before `git push`.
2. Between that local merge and this session resuming, `origin/develop` advanced 4 more
   commits, including PR #964 (`a997a95f`) which added
   `FlexCategoriesController.cs`/`FlexTypesController.cs` (in a different location than
   expected — `a client.Services.Core`, not `a client.Registry.API`) plus
   `CategoryPhotosPanel.jsx`/`TypePhotosPanel.jsx`.
3. `git diff origin/develop..HEAD --stat` (comparing the CURRENT, advanced
   `origin/develop` against the stale local HEAD) showed those 4 files as pure deletions —
   they exist on the current remote but not yet in the stale local merge.
4. `git merge-base` + walking `git log --oneline <old-merge-parent>..origin/develop`
   confirmed the real cause: origin had moved, not that anything deleted the files.
5. Re-fetching and re-merging fresh `origin/develop` produced a clean merge (zero conflict
   markers) and made the "deletions" disappear — the files were simply pulled in.

## Implications for Jengo

- When resuming a worktree that has local commits ahead of `origin/<branch>` (`git status`
  shows "ahead of 'origin/...' by N commits"), do not trust a diff against `origin/develop`
  at face value until confirming `origin/develop` hasn't moved since that local work was
  done. Always `git fetch origin develop` first, then compare merge-bases.
- A large deletion block in a diff during PR review is not automatically a
  scope-mismatch/stowaway-deletion finding (see
  `review-verify-deferral-target-actually-covers-deferred-sites.md` and sibling "stowaway"
  checks in the review protocol) — it can be pure staleness. Before flagging it as a defect,
  check whether the deleted files exist on the CURRENT `origin/develop` and whether a fresh
  merge makes the deletion disappear.
- This is a variant of the existing "PR open, zero reviews, base branch went stale" pattern
  (`pr-open-zero-reviews-head-sha-already-ancestor-of-active-branch.md`) but inverted: there
  the PR's own commit was stale-but-already-shipped; here the worktree's LOCAL merge
  resolution itself went stale while sitting unpushed.

## Connections to Existing Knowledge

- `knowledge/git-stash-mid-merge-drops-merge-head-shared-across-worktrees.md` — another
  case of a resumed/interrupted merge state needing careful handling.
- `knowledge/stacked-pr-base-deleted-auto-close-recovery.md` — different mechanism, same
  family of "the branch graph moved while this PR/worktree sat idle" problems.
- `knowledge/review-restricted-date-function-replacement-source-timezone-869efjugb.md`-style
  entries in the review protocol's "run before forming verdict" checklist — this pattern
  belongs in the same family: verify a suspicious diff signal against ground truth
  (current origin state) before concluding it's a defect.

## Actionable Takeaways

- Before reviewing/merging ANY resumed worktree with local-only commits: `git fetch origin
  <base>`, then `git log --oneline origin/<base>..HEAD` and `HEAD..origin/<base>` to see
  both directions, then re-merge fresh `origin/<base>` even if a local merge commit already
  exists. Re-run the full build+test suite on the result before pushing — a re-merge can
  pull in real new code (here, 4 sibling commits including a new gallery-photo feature)
  that needs its own verification pass, not just a "no conflict markers" check.
- Don't diagnose "this PR deletes sibling files" from `git diff origin/<base>..HEAD --stat`
  alone when the branch is known to have a local merge that could be stale — confirm with
  `git merge-base --is-ancestor <local-merge-parent-2> origin/<base>` first.
