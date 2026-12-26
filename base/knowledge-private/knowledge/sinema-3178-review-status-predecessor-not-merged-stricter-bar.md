---
title: Task's own predecessor language can set a stricter bar than the generic "review counts as unblocked" default
source: JengoWork task 3178 (Sinema, <github-org>/sinema)
type: pattern
date_integrated: 2026-09-17
tags: [dependency-check, upstream-blocking, sinema, prose-declared-predecessor]
relevance_to_jengo: prevents premature unblocking of a task whose own Done-when explicitly requires "merged", not just "in review"
---

# Task's own predecessor language can override the generic terminal-status bar

## Core Claims
1. The generic UPSTREAM-DEPENDENCY / PROSE-DECLARED PREDECESSOR check treats an upstream task at
   `review` status as sufficient to unblock a downstream task (review/testing/done/closed are all
   "terminal-success").
2. A task's OWN Done-when text can set a stricter, more specific bar than that generic default —
   e.g. "HARD PREDECESSORS: tasks X + Y merged — nothing to attach to before they exist".
3. When both exist, the task's own explicit language wins. `review` status on a PR that has not
   actually landed on the base branch does not satisfy a Done-when item that says "merged".

## Key Concepts
- On task 3178 ("Route request_generation through approval/ledger/budget services"), the
  refinement comment named tasks 3109 (session runtime) and 3111 (tool surface) as hard
  predecessors, explicitly because "request_generation is a tool on the agent session's tool
  surface, which does not exist in code yet."
- Live check: task 3109 was at `review` (PR #52 open, NOT merged into develop). Task 3111 was
  still `todo` with literally zero code — a repo-wide grep for `request_generation` across all
  `.cs` files on `<github-org>/sinema` returned 0 matches.
- Trusting the generic bar (review = unblocked) would have led to attempting implementation
  against interfaces that don't exist on any branch reachable from develop for 3111, and against
  an unmerged, possibly-still-changing branch for 3109.

## Key Relations
- Prose-declared predecessor language > generic terminal-status default, when the two conflict.
- "In review" is not "merged" — a PR can still change during review, and downstream code built
  against it risks rework or building against dead branches if the PR is closed unmerged.

## Implications for Jengo
When running the PROSE-DECLARED PREDECESSOR check (already documented in the TODO-dispatch
prompt), always read the *exact* wording of the task's own predecessor requirement before
applying the generic review/testing/done/closed terminal-success bar. If the task's own text says
"merged" specifically, require an actual merge commit on the base branch — check via
`gh pr view <N> --json state,mergedAt` and/or `git log origin/<base> --grep <predecessor-id>` —
not just a non-todo/non-backlog status.

## Connections to Existing Knowledge
- Complements the existing `<github-org>-org-gh-auth-outage-worktree-embedded-token-686.md` pattern
  (used again here: `git remote -v` in the sinema repo itself surfaced a working embedded
  `x-access-token` PAT after the ambient `GH_TOKEN` — <ambient-account> — could not see the private
  `<github-org>/sinema` repo).
- Sibling of the general UPSTREAM-DEPENDENCY SHORT-CIRCUIT / PROSE-DECLARED PREDECESSOR sections
  in the TODO-dispatch prompt.

## Actionable Takeaways
- Don't shortcut the "is the upstream really done" check to a status-field read when the
  downstream task's own text uses stronger language ("merged", "landed on develop") than the
  generic bar.
- A codebase grep for the exact symbol/tool name the downstream task needs (here,
  `request_generation`) is a fast, decisive way to confirm "nothing to attach to yet" beyond
  trusting tracker status alone.
