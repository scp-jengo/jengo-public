---
title: JengoMail (<github-org>/jengomail) tickets sometimes land as a direct commit to develop, never a PR, never linked back to JengoWork
source: Task 1502 (Batch-approvals met itemlijst + click-through naar het bericht)
type: pattern
date_integrated: 2026-09-09
tags: [jengomail, todo-dispatch, already-shipped, direct-commit, git-log-grep, jengowork]
relevance_to_jengo: prevents re-implementing a fully-shipped JengoMail feature and stacking a redundant PR/branch on top of it
---

# JengoMail: ticket work sometimes ships as a bare commit to develop, with zero PR and zero JengoWork trace

## Core Claims

1. `<github-org>/jengomail` mixes two implementation styles on the SAME `develop` branch: most
   tickets go through the normal worktree -> PR -> merge flow (PRs #1-#6, all merged), but
   several individual tickets are committed DIRECTLY to `develop` with a commit message of the
   exact shape `<Dutch summary> (ticket <id>)` and a `Co-Authored-By: Claude Fable 5` trailer —
   no branch, no PR, no ClickUp/JengoWork comment ever posted.
2. Task 1502 ("Batch-approvals met itemlijst + click-through naar het bericht") is one of these:
   commit `4a2a59c` (2026-09-04, "Batch-approvals met itemlijst en click-through (ticket 1502)")
   fully implements the task — new `move_messages`/`delete_messages` proposal action types,
   `Proposal.ItemsJson` resolved at creation (also for single-message actions), the proposals-UI
   item list with click-through into a side panel, and a target-folder fallback search after
   execution — and even documents its own e2e test in the commit body. The JengoWork task itself
   had ZERO comments and sat at `todo` the whole time.
3. All of Step 0's standard existing-work detection layers (comment scan, `gh pr list` by ID/topic/
   merged-state, `git worktree list`) miss this class of gap, because there is no PR and no
   worktree at all — the only place the linkage exists is the commit message itself.
4. Sibling tickets 1319/1464/1468/1469/1470/1491 were bundled into ONE PR (#2, "Board 37
   todo-batch") with a body that explicitly lists all 6 task IDs — a different, also-undetected-
   by-PR-ID-search shape (the phased-roadmap/bundled-PR pattern already documented elsewhere),
   but 1502's own commit sits adjacent in history and is a THIRD shape: single-ticket, no PR at
   all, not even bundled.

## Key Relations

- `git worktree list` / `gh pr list` (any state/search variant) only surface work that went
  through a branch — they are structurally blind to a same-branch direct commit.
- The commit message convention `(ticket <id>)` is the ONLY reliable anchor for this class of
  gap; grepping full task IDs against `git log --all --oneline -i --grep "<id>"` on the target
  repo finds it in one call, cheaper than the entire existing-PR search machinery in Step 0.

## Architecture / Mechanism

n/a — this is a workflow/process observation about how this specific repo has been operated
across sessions, not a code mechanism.

## Implications for Jengo

For ANY future `todo` dispatch on a `<github-org>/jengomail` task (or any other repo showing the
same mixed PR/direct-commit pattern): before allocating a worktree, run
`git log --all --oneline -i --grep "<taskId>"` on the base repo IN ADDITION TO the standard
comment/PR/worktree searches in Step 0 — do not assume "no comments + no open PR + no matching
worktree" means genuinely untouched. If a matching commit exists, diff it against every Done-when
item, confirm no later commit touching the same files regressed it (`git log <sha>..origin/
<base> -- <files>`), do a fresh build/test pass, and route straight to `testing` with a
consolidating "already shipped" comment instead of re-implementing.

## Connections to Existing Knowledge

- Sibling of the "phased-roadmap-comment-merged-phases-never-linked-back-to-clickup" and
  "duplicate-ticket-near-identical-id-feature-shipped-under-sibling-task" family already
  referenced in the TODO-dispatch prompt (Step 0, items 5c/5d) — same root failure (shipped work
  never linked back to the tracker) but a distinct detection gap: those rely on a PR search
  eventually surfacing something; this one has no PR at all, ever, for the ticket in question.

## Actionable Takeaways

- On jengomail specifically, always run the direct-commit grep before implementing.
- More generally: when a repo's own git history shows evidence of an agent committing straight
  to `develop` with a ticket-ID-bearing message (not just this repo), treat that as a durable
  repo convention, not a one-off, and check for it on every future task in that repo.
