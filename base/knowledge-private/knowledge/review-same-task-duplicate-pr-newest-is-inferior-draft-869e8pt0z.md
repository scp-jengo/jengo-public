---
title: "Close all but the newest PR" breaks when two sessions race the same task and the newest PR is an inferior duplicate
source: Task 869e8pt0z (seo-god, MCP server for ChatGPT/Claude connectors), PR #643 vs PR #644
type: pattern
date_integrated: 2026-08-07
tags: [code-review, concurrent-dispatch, duplicate-pr, clickup, seo-god, worktree-hygiene]
relevance_to_jengo: refines the review protocol's Step 2 "Multiple open PRs exist → close all but the newest" rule with a case where blindly following it would have discarded the correct, fully-verified PR in favor of an incomplete draft
---

# "Close all but the newest" assumes the newest PR supersedes the others — it doesn't always

## Core Claims

1. Two orchestration sessions were dispatched to the same TODO task (869e8pt0z) close enough
   in time that the second session's own worktree/branch creation happened *after* the first
   session had already opened a fully-implemented, tested PR (#643) and posted a ClickUp
   comment reading "Working in a separate worktree/branch feature/869e8pt0z-mcp-server...
   please don't pick this one up in parallel in the meantime." The second session's dispatch
   had already started before that warning was visible, and it used a *different* branch name
   (`feature/869e8pt0z-mcp-server`, plural, vs. the first session's `feat/869e8pt0z-mcp-server`,
   singular) — different enough that neither git nor the worktree pool's naming convention
   caught the collision. It produced PR #644: still a draft, zero test files, a visibly smaller
   Program.cs diff (6 lines vs. 23), missing the discovery controller entirely.
2. The review protocol's Step 2 instruction ("Multiple open PRs exist → close all but the
   newest") is written assuming later == more complete (e.g. a fixup PR superseding an earlier
   attempt after CHANGES REQUESTED). That assumption fails for genuine concurrent-dispatch
   collisions: the *newest* PR by timestamp can be the *least* complete, because it was
   started later but by a session that did strictly less work before opening it.
3. The correct signal for "which PR wins" here is not recency, it's completeness: draft vs.
   ready, test coverage present vs. absent, and whether the diff's own file list covers every
   piece the task's technical notes call out (e.g. this task explicitly required an ownership
   check the MCP tool had to re-implement — #643 had it with a dedicated test class, #644's
   file list didn't even include a test project).
4. A "please don't pick this up in parallel" comment posted by an implementing session is not
   an actual lock — it's advisory, and only effective against sessions that read it *before*
   starting their own dispatch. A second session already mid-flight when the comment posts will
   still produce a duplicate PR regardless.

## Architecture / Mechanism

Review sequence that caught this (Step 2 of the review protocol, right before merging):
1. `gh pr list --repo <owner>/<repo> --state open --json baseRefName,number,title` — run as
   part of the routine stacked-PR-base check — surfaced a second open PR with the *exact same
   title* and task-ID tag as the one already fully reviewed.
2. `gh pr view <newer-number> --json isDraft,files,createdAt` showed: `isDraft: true`, no test
   files in the changed-file list, and a `createdAt` ~27 minutes after the first PR's last
   update — i.e., created *after* the first PR was already open, reviewed-ready, and had posted
   its own "don't parallel this" warning.
3. Decision: close the draft duplicate as superseded (`gh pr close <N> --comment "Superseded by
   #<other> — same task, #<other> was opened first, has full test coverage and is fully
   verified; this draft duplicate has neither."`), then proceed to merge the complete PR.
4. Cleanup: delete both the merged PR's local worktree/branch (normal post-merge hygiene) *and*
   the closed duplicate's now-orphaned remote branch (`gh api .../git/refs/heads/<branch> -X
   DELETE`) — a closed-without-merge PR does not auto-delete its branch the way
   `gh pr merge --delete-branch` does, so it would otherwise sit forever as a stale ref with no
   open PR pointing at it.

## Implications for Jengo

- When Step 2's `gh pr list --state open` search turns up more than one PR for the same task
  ID, do not default to "keep the highest PR number." Fetch `isDraft`, `files`, and `createdAt`
  for each and compare on completeness first: a non-draft PR with test coverage beats a draft
  with none, regardless of which was opened later.
- Treat an implementing session's own "please don't pick this up in parallel" comment as a
  signal that a collision *may* be in flight, worth an extra `gh pr list` check before trusting
  a single-PR assumption at review time — not as a guarantee no collision occurred.
- After closing a duplicate PR, check for and delete its orphaned remote branch explicitly;
  `gh pr close` alone leaves it dangling.

## Connections to Existing Knowledge

- [[fresh-concurrent-dispatch-open-unmerged-pr-short-circuit]] — the TODO-dispatch-side mirror
  of this race (second session finds the first already *finished*, stands down without
  building); this doc is the REVIEW-side case where both sessions finished (one fully, one as
  an abandoned draft) and a human/reviewer session has to arbitrate between two finished PRs.
- [[wip-branch-duplicates-not-yet-merged-sibling-pr-mechanism]] — a related but distinct shape:
  that doc is about two *different* companion tasks independently building the same shared
  mechanism; this doc is the *same* task ID racing two independent full implementations.
- [[seo-god-mcp-refinement-ownership-scoping]] — the earlier refinement/watchdog history for
  this same task (869e8pt0z), for context on why the task needed three prior sessions before
  reaching a real implementation attempt.

## Actionable Takeaways

- Step 2's "multiple open PRs → close all but the newest" should read "close all but the most
  complete" — check `isDraft` and test-file presence before trusting PR number/timestamp order.
- A duplicate-dispatch collision can use a differently-punctuated branch name (`feat/` vs.
  `feature/`) that evades naming-convention-based collision detection; don't rely on branch name
  matching alone to rule out a concurrent duplicate.
- `gh pr close` does not delete the branch — clean it up separately when closing a superseded
  duplicate, or it lingers as a stale ref indefinitely.

## Update 2026-09-05 (task 1493, taskmanager, PR #55 vs PR #57 — newest was the BETTER one)

A second confirmed collision, opposite direction from the original finding: here the *newer*
PR (#57, opened ~13 min after #55, same task, both non-draft) was the *more* complete one —
a dedicated page wired into the sidebar/routing with double admin-gating (render guard +
`selectView` guard), a shared-helper extraction matching the task's own "reuse
BoardAccess.tsx's logic" instruction, and 5 new automated tests, versus #55's simpler
topbar-modal with no dedicated tests and hand-rolled revoke logic duplicating BoardAccess.tsx.
This confirms the original finding's own point 2 both ways: recency alone predicts nothing
about completeness, in *either* direction. The fix is unchanged — always diff `isDraft`,
`files`, and (new signal, not in the original doc) `mergeable`/`mergeStateStatus` before
picking a side.

The `mergeable` check was the cheapest tell here and is worth adding to the routine
Step-2 comparison: `gh pr view <N> --json mergeable,mergeStateStatus` for each candidate.
#55 came back `CONFLICTING`/`DIRTY` against `develop` (both branches had appended their own
entry to the same `AGENT_PROGRESS.md` tail, and develop had also moved on by the same 7
commits both branches were missing) while #57 came back `MERGEABLE`/`CLEAN` — a live,
zero-cost signal that #55 would need conflict resolution just to land, on top of already
being the thinner implementation. Cross-checking `gh api .../compare/develop...<sha>` for
`ahead_by`/`behind_by`/`status` on both candidates makes this concrete before reading either
diff in full.
