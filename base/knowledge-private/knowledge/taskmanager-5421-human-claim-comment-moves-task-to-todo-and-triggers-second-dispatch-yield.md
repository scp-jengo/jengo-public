# TaskManager 5421: a human "CLAIM (concurrency guard)" session triggers the TODO dispatch it was meant to prevent

Date: 2026-10-14. Task 5421 ("Jengo working" strip drill-down, epic 5408 Board Views), JengoWork board 3.

## What happened
- the owner's own session (signed "Sprint-3 run 14-10") posted `CLAIM (concurrency guard)` on the task at 02:20:18Z:
  worktree `E:/projects/taskmanager-worktrees/t5421`, branch `feature/5421-jengo-strip`, based on origin/develop 2a8a2ad.
  It then moved the task planned -> todo -> busy.
- The planned -> todo hop is itself the orchestrator's TODO trigger. This session was dispatched at 02:20:21Z, three
  seconds after the claim and while the task already read `busy`.
- Nothing existed yet on GitHub (no branch, no PR for 5421 in `<github-org>/taskmanager`) and nothing on this host
  (`git worktree list` has no 5421 entry; there is no `E:` drive on the orchestration host). The claimant works on
  another machine, so none of the usual worktree-based live-vs-stale checks can see it.

## Why the existing short-circuits do not fire
- FRESH-CONCURRENT-DISPATCH needs a PR/comment from a finished first session. Here there is only a claim.
- Step 4f (different-ID duplicate) greps `git worktree list`, which is blind to a worktree on another machine.
- The claim comment is the only evidence. Read the task metadata first: `status == busy` plus a claim comment less than
  a few minutes old = a live sibling, not a stale one.

## Decision rule
1. Task status `busy` and a claim comment naming a worktree/branch (written in the last hours) = a live owner. Do not
   allocate a worktree, do not open a draft PR, do not touch status (moving to `review` would clobber the owner's lane).
2. Do not post a second comment: the claim already says everything a teammate needs (comment-noise guard).
3. Re-fetch the task and `gh pr list --search <id>` once to confirm nothing is open, then exit with a one-line reflection.
4. If the claim goes stale (hours old, no branch on origin, task still `busy`), that is the unstick sweep's job
   (see jengo-cloud-workspace-3671 notes), not a reason to start a competing implementation.

## Cost avoided
A full competing implementation of an epic child (levels 1-3 of a 4-level drill-down, server counts, EN+NL, Playwright
at two widths, effort 5) racing the owner's branch, ending in two PRs on the same files
(`HumanAttentionView` and its `jengoWorking` extension point from PR #339).

Related: [[taskmanager-5412-human-attention-pr338-review-changes-requested-inline-approve-guess-changes-strands-rc40]]
(the view this strip lives in), [[taskmanager-5408-board-views-epic-picture-sync-4-columns-held-at-70]] (epic).
