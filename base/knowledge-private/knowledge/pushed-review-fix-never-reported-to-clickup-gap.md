---
title: A completed, pushed review-feedback fix can sit unreported for hours — git status alone won't catch it
source: task 869eg0pck (a client-platform, PR #885), 2026-08-10
type: pattern
date_integrated: 2026-08-10
tags: [clickup, orchestration, review-loop, worktree, silent-completion]
relevance_to_jengo: closes a detection gap in the existing "reused worktree" checklist (Step 0, items 4/4b of the TODO-task prompt)
---

# A completed, pushed review-feedback fix can sit unreported for hours — `git status` alone won't catch it

## Core Claims

1. A prior session on task 869eg0pck fully addressed a CHANGES REQUESTED review on PR #885
   (a client-Insights/a client-platform): wrote the fix, verified it end-to-end with a real
   deploy, committed (`ab46092b`), and pushed it to the PR branch. CI ran and passed on that
   exact commit.
2. It never posted a ClickUp comment or moved the task status. The task sat at `todo` for
   ~4 hours (commit at 12:18 UTC, next dispatch at ~16:27 UTC) with fully correct, verified,
   already-pushed work completely invisible on ClickUp.
3. The existing "reused worktree" detection checklist (Step 0 items 4/4a/4b in the TODO-task
   prompt) explicitly checks `git status` / `git diff HEAD --stat` for **uncommitted** work —
   the "ABANDONED-WIP-NO-PR VARIANT" pattern. That check is a **false negative** here: this
   worktree's `git status` was clean (`nothing to commit, working tree clean` except an
   untracked `__pycache__/`), because the work was already committed *and pushed*, not left
   as WIP.
4. The only way to discover the completed work was to compare the worktree's `git log` HEAD
   commit against the most recent ClickUp comment: the fix commit (12:18 UTC) postdated the
   CHANGES REQUESTED review comment (11:47 UTC) by ~30 minutes, and the commit message itself
   named the PR number and review it was responding to — but nothing tied that back to
   ClickUp.

## Key Concepts

- **Uncommitted-WIP gap** vs. **pushed-but-unreported gap**: two structurally different
  "prior session did real work but didn't finish the loop" failure modes. The first leaves a
  dirty worktree; the second leaves a clean one with real commits on the remote branch. Any
  detection heuristic keyed on `git status`/`git diff --stat` only covers the first.
- **The report-back step is a distinct action from the work itself.** A session can complete
  100% of the technical work (implement, verify, push) and still fail the task if it never
  performs the ClickUp write-back — from ClickUp's perspective (and the orchestrator's
  re-queue logic) that work doesn't exist yet.

## Key Relations

- Existing worktree-reuse detection (`worktrees.pool.md` cross-check, `git worktree list`,
  `git status`) → catches *uncommitted* leftover work, not *pushed, unreported* work.
- Comparing `git log` on the existing PR branch against the latest ClickUp comment's
  timestamp → is the general-purpose way to detect this: if the branch's HEAD commit is newer
  than the last ClickUp comment AND that comment was a CHANGES REQUESTED / feedback comment,
  the fix likely already happened and just needs to be reported.

## Architecture / Mechanism

Detection sequence that actually caught this (task 869eg0pck):
1. `git worktree list` in the base repo surfaced an existing worktree for this task
   (`C:/projects/a client-platform-869eg0pck`), matching the open PR's branch.
2. `git status` in that worktree showed clean (no uncommitted changes) — the existing
   ABANDONED-WIP-NO-PR check would have concluded "nothing here, proceed as fresh."
3. `git log --oneline -5` showed the HEAD commit's message directly referencing "PR #885
   review" and the exact reviewer complaint (lock released before build phase) — i.e. the
   commit message itself proved it was a response to specific ClickUp review feedback.
4. Cross-referencing that commit's timestamp (`git log -1 --format=%ai`) against the
   ClickUp comment timestamps confirmed the fix postdated the review and nothing newer
   existed on ClickUp — meaning the loop between "fix pushed" and "fix reported" was open.
5. `gh pr view --json headRefOid` confirmed the pushed commit was in fact the PR's current
   head (not stranded on a different branch) and CI had already run and passed on it.

## Implications for Jengo

When a TODO-task dispatch finds an existing worktree/branch for the task (Step 0 item 4),
and `git status` is clean, do not stop at "no WIP to recover, proceed as if untouched."
Instead:
- Run `git log <branch> --oneline -5` and read the commit messages for review/task
  references.
- Compare the newest commit's timestamp against the most recent ClickUp comment's timestamp.
  If the commit is newer and no ClickUp comment/status-change followed it, the work is done
  and unreported, not undone.
- Verify the commit is genuinely the PR's current head (`gh pr view --json headRefOid`) and
  CI is green on it before treating it as trustworthy, then skip straight to independent
  verification + report-back (comment + status change) — do not re-implement or duplicate
  the fix.

## Connections to Existing Knowledge

- Sibling pattern, opposite failure shape: `worktree-pending-diff-prior-session.md`
  (uncommitted WIP recovery).
- Sibling pattern, same root cause (work done, ClickUp never told): the "MANDATORY
  VERIFY-BEFORE-REPORT" requirement in the TODO-task prompt exists for exactly this class of
  bug, but that only protects the *current* session's own report-back — it doesn't help a
  *later* session discover a *previous* session's silent completion.
- See also `phased-roadmap-comment-merged-phases-never-linked-back-to-clickup.md` — same
  underlying failure family (completed work invisible to ClickUp), different mechanism
  (there: merged PRs with no task-ID reference at all; here: a live open PR whose branch
  simply outran its own ClickUp trail).

## Actionable Takeaways

- Extend Step 0 item 4/4b's worktree-reuse check: after confirming `git status` is clean,
  still run `git log` on the branch and diff its HEAD timestamp against the latest ClickUp
  comment before concluding "nothing to recover here." A clean working tree only rules out
  uncommitted WIP — it says nothing about pushed-but-unreported commits.
- When this pattern is found: do NOT re-implement. Independently verify the already-pushed
  fix (read the diff, confirm it addresses the specific reviewer complaint, confirm CI is
  green on that exact commit), then report it — post the ClickUp comment and move status —
  exactly as if this session had just finished the fix itself.
