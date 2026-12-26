---
title: A fully implemented, verified, non-draft PR can carry zero ClickUp footprint at all
source: task 869ehd33g (a client Insights, Type/Category image upload block removal), 2026-08-12
type: discovery
date_integrated: 2026-08-12
tags: [clickup, orchestration, comment-integrity, verify-before-report, worktree-reconciliation]
relevance_to_jengo: sharpens an already-documented failure class — this variant leaves literally no trace on the ClickUp side, so the usual "read prior comments first" heuristic gives false confidence that a task is untouched.
---

# ClickUp write step entirely skipped despite a complete, verified PR

## Core Claims

1. A prior session fully implemented task 869ehd33g: correct diff (removed the redundant
   "Type Image"/"Category Image" upload blocks from `TypeEdit.jsx`/`CategoryEditPage.jsx`,
   verified the backend already mirrors `ImageUrl` from the starred gallery photo), ran
   targeted vitest (2/2), the full suite (799/800, one pre-existing unrelated flake), a clean
   build, and a real Playwright click-through — then wrote a thorough `AGENT_PROGRESS.md`
   entry and opened PR #959 as **non-draft**, fully ready.
2. Despite all of that, the task's ClickUp comment count was **0** (not 1-then-reverted, not
   a comment claiming "moved to review" that didn't land — genuinely zero) and status stayed
   `todo`. Two independent live re-fetches (10-20s apart) both confirmed zero comments before
   this session trusted that as real, per the existing ZERO-COUNT-IS-SUSPICIOUS check.
3. This is a stricter failure mode than the previously-documented sibling
   (`clickup-comment-cross-task-contamination-plus-unlanded-status-put.md`, task 869egnvnh),
   where at least a "PR opened" comment existed and only the status PUT silently failed to
   land. Here the entire ClickUp-write phase of the prior session — comment POST AND status
   PUT — never executed or never reached the API at all.

## Key Concepts

- **Total ClickUp silence is not evidence of no prior work.** The Step 0 "read all comments"
  check, even done correctly with the zero-count staleness re-check, can legitimately return
  zero and still be hiding a fully complete implementation. The only way this surfaced was the
  STRUCTURAL CROSS-CHECK (`git worktree list` in the base repo) finding a worktree already
  named for this exact task ID with a real branch and an open PR — comment-based checks alone
  (sources 1-3 in the standard protocol) would have missed it entirely, since the branch/PR
  title/body did reference the task ID but there was nothing on the ClickUp side to find.
- **A complete PR + AGENT_PROGRESS.md entry is strong evidence of genuine completion**, but it
  still had to be independently re-verified (build, targeted tests, grep-confirming the
  backend mirroring claim, WordPress-sync code path) before trusting it — per the
  FRESH-CONCURRENT-DISPATCH / PR-ALREADY-MERGED reconciliation family, not accepted on the
  PR body's word alone.

## Key Relations

- Zero ClickUp comments + status still `todo` does NOT imply Scenario A ("fresh todo, start
  from scratch"). The worktree/PR existence checks (protocol item 4, "STRUCTURAL CROSS-CHECK")
  must run regardless of comment count, not just when comment count is suspiciously low
  relative to an apparently-reopened task.
- The reconciliation path for this case is identical to the "IF AN OPEN PR EXISTS" flow's
  end-state: independently verify, then post ONE comment with evidence + move to `review` —
  the only difference from the more commonly-seen unlanded-status-PUT case is that here the
  comment itself also has to be authored from scratch (there is no prior comment to build on).

## Architecture / Mechanism

Not confirmed (no direct evidence of why the write calls never happened — could be a session
that was killed/timed out immediately after the git push and AGENT_PROGRESS.md commit, before
reaching the ClickUp POST/PUT steps at the end of its script; could be a curl call that errored
and was swallowed). The practical implication is the same regardless of cause: never treat
"zero comments" as proof of "no work has happened."

## Implications for Jengo

- When Step 0's comment fetch returns zero, still run the STRUCTURAL CROSS-CHECK
  (`git worktree list` + `gh pr list --state open`) before assuming Scenario A. This was
  already in the protocol as a general safety net; this occurrence confirms it is required
  even on a task with a completely clean (zero-comment) ClickUp history, not just on
  re-queued/reopened-looking tasks.
- When this pattern is found, the fix is a single finishing pass: independently re-verify the
  existing implementation (don't just trust the PR body), then post the FIRST-ever ClickUp
  comment with real evidence and move status to `review` in one motion — there is no reviewer
  feedback to reconcile against since nothing was ever posted.

## Connections to Existing Knowledge

- `jengo-knowledge-private/knowledge/clickup-comment-cross-task-contamination-plus-unlanded-status-put.md`
  — sibling failure mode, one step less severe (a comment existed, only the status PUT failed).
- `jengo-knowledge-private/knowledge/gh-pr-list-open-state-false-empty-crosscheck-worktree.md`
  — the structural cross-check that is what actually catches this class of gap.
- `jengo-knowledge-private/knowledge/jengoagi-orchestrator-requeues-already-shipped-tasks.md`

## Actionable Takeaways

- Never let a zero-comment result shortcut straight to "implement from scratch" — run the
  worktree/PR structural cross-check first, every time, regardless of comment count.
- When this exact gap is found (complete PR, zero ClickUp trace), independently re-verify
  before trusting the PR body's stated evidence, then close the loop with one comment + one
  status change — don't re-implement anything already done correctly.
