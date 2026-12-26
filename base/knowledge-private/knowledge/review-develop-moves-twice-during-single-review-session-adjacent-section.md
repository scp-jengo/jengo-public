---
title: A stale PR's develop-merge can need a second round mid-review — and the second wave can touch the exact section you're reviewing
source: task 869egbcjz (a client Insights, a client-platform, PR #909)
type: pattern
date_integrated: 2026-08-10
tags: [code-review, merge-conflict, concurrent-dispatch, worktree-pool, race-condition]
relevance_to_jengo: orchestration sessions review PRs that have sat open for hours/days on a
  high-throughput repo; the "merge develop in, resolve, push" step is not a one-shot action
  when the repo merges multiple PRs per minute
---

# Develop can move again inside the verification window of your own conflict-resolution merge

## Core Claims

1. A PR that has sat open (task in `review`, no comment activity) for even a few hours on a
   fast-moving repo can be several commits behind develop by review time — `gh pr view` reports
   `mergeable: CONFLICTING` even though the original PR content is fine.
2. Merging develop in once, resolving conflicts, and pushing is not guaranteed to leave the PR
   mergeable — on a repo where multiple sibling PRs merge within minutes of each other, a second
   commit can land on develop during the few minutes it takes to rebuild/typecheck/verify the
   first merge, putting the PR back into `CONFLICTING` (`behind_by` > 0 again) immediately after
   push.
3. The second wave is not necessarily unrelated: a sibling task working the SAME page (a
   different homepage section, in this case) can land in that exact window, meaning the
   re-conflict isn't noise — it's new information relevant to the review's own acceptance
   criteria (here: "no layout gap where the two sections used to be" depends on what code is now
   actually adjacent to the removed sections, not on the file's state at PR-open time).

## Key Concepts

- **mergeStateStatus polling lag**: immediately after `git push`, GitHub's `mergeable` field
  returns `UNKNOWN` for several seconds before settling to `CLEAN`/`CONFLICTING` — always
  re-poll after a short delay rather than trusting the first read post-push.
- **Verification-window race**: `npm run build` / `tsc --noEmit` / CI takes real wall-clock time;
  on a repo merging PRs every few minutes, that window is long enough for develop to move again.

## Implications for Jengo

- After resolving a develop-merge conflict and pushing, re-run the ahead/behind compare
  (`gh api repos/.../compare/develop...<new-head-sha>`) — don't just trust the pre-merge
  `mergeable` read. If `behind_by > 0` again, merge again. Loop until `status` is `identical` or
  `ahead` and `mergeable` settles to `MERGEABLE`/`CLEAN`.
- When the second (or later) merge round touches a file/section directly adjacent to what the
  task under review is about, treat it as real signal, not just merge noise — re-verify the
  specific acceptance criterion it's adjacent to (e.g. re-check "no layout gap" against the
  freshly merged code) rather than assuming the first check already covered it.
- This is a variant of `stacked-pr-base-deleted-auto-close-recovery.md`'s
  "STACKED-SIBLING-MERGES-INTO-YOUR-BRANCH" case, but the race surface is develop itself moving
  forward (not a sibling PR based on your own branch) — same mitigation (re-verify after any
  push-then-recheck cycle), different trigger.

## Connections to Existing Knowledge

- [[stacked-pr-base-deleted-auto-close-recovery]] (sibling-merge race variant)
- [[concurrent-worktree-dispatch-detection]] (general concurrent-session detection)

## Actionable Takeaways

- Treat "merged develop in, pushed, mergeable now CONFLICTING again" as expected behavior on a
  busy repo, not an anomaly — loop the merge-verify-push cycle until it actually settles clean,
  and don't skip the re-verification of any acceptance criterion whose surrounding code changed
  in the later round.
