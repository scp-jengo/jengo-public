---
title: TODO-task PR search missed a same-day merged PR because it only checked --state open
source: task 869ej9n6y (a client-platform, a client Insights)
type: discovery
date_integrated: 2026-08-15
tags: [orchestration, clickup, github, duplicate-dispatch, agent-coordinator]
relevance_to_jengo: closes a real blind spot in the TODO-task Step 0 "check for existing PR" protocol that let this session nearly re-implement already-shipped work
---

# TODO-task PR search missed a same-day merged PR because it only checked --state open

## Core Claims

1. `BuildTodoTaskPrompt`'s Step 0 "existing PR" search (in `jengo-agi/Services/AgentCoordinator.cs`) ran `gh pr list --state open --search "<taskId>"` as its primary ID-based check — which is structurally blind to a PR that already **merged** for the exact same task ID.
2. On task 869ej9n6y, a concurrent/prior session had already implemented and merged the entire feature (PR #1042, same-day) with a commit message containing the literal task ID — but every one of the documented Step 0 sources (comment scan: 0 comments; `--state open --search`: correctly `[]`; topic-keyword fallback: guessed phrase "type detail edit" didn't match the actual title "type detail page"; structural cross-check: no local worktree existed yet) missed it.
3. The merge was only discovered by accident, in the printed output of `git worktree add -b <branch> <path> origin/develop` ("HEAD is now at 30ffedb9 feat: ... (869ej9n6y) (#1042)") — a side effect of checking out the base branch's tip, not a deliberate check.

## Key Concepts

- **State-scoped PR search blind spot**: any `gh pr list --state open` search cannot see a PR that has already merged, no matter how precisely the search term matches. This is different from the already-documented wrong-GH-account silent-empty-list gap — this one fires even on the correct account, with a perfectly matching search term.
- **Topic-keyword guessing is unreliable**: a human-readable paraphrase of a task title ("type detail edit") is not guaranteed to intersect with the actual PR title's wording ("type detail page") — full-text search only helps if the words actually overlap.

## Key Relations

- A task ID embedded literally in a PR title/commit message is the single highest-precision signal available for "has this already shipped" — higher precision than topic keywords, higher than worktree existence — yet the existing protocol only spent that signal on OPEN PRs, reserving `--state all` for narrower sub-cases (phased-roadmap comments, near-identical-ID duplicates, PR-already-merged-per-existing-comment).
- Fresh tasks with 0 comments are exactly the case most likely to be missed, since they have no comment-thread breadcrumb pointing at the merged PR either.

## Implications for Jengo

Every TODO-task dispatch should run one extra, cheap, unconditional check before allocating a worktree: `gh pr list --state all --search "<taskId>"`. If it returns a MERGED PR, route directly into the PR-ALREADY-MERGED SHORT-CIRCUIT logic instead of proceeding toward implementation. This is a one-call addition with no meaningful cost, and it removes reliance on an accidental discovery mechanism (worktree-checkout console output) that won't reliably repeat.

## Connections to Existing Knowledge

- Sibling of `gh-pr-list-open-state-false-empty-crosscheck-worktree.md` (open-state search missing a PR that a worktree existence check catches) — same family of bug (state-scoped blind spot), different catching mechanism (this one caught by base-branch checkout output, not worktree listing, since no worktree existed).
- Sibling of `fresh-concurrent-dispatch-open-unmerged-pr-short-circuit.md` — that pattern covers a still-OPEN sibling PR from a concurrent session; this one covers the case where the sibling PR already fully merged before this session's Step 0 even ran.

## Actionable Takeaways

- Fixed at the source: `jengo-agi/Services/AgentCoordinator.cs`'s `BuildTodoTaskPrompt` now includes an explicit "3b. MERGED-PR ID SWEEP" step running `gh pr list --state all --search "<taskId>"` before worktree allocation, committed same session (commit `af98f85`).
- When this blind spot IS hit (i.e. discovered late, via worktree-checkout output or otherwise): don't re-implement. Diff the merge against the task's own Done-when line item-by-item — a merge that otherwise matches the spec closely can still leave a narrow, real gap (in this case: the task named two specific non-privileged roles needing regression coverage, but the merged PR's tests only covered one of them). Ship a small, additive follow-up PR for exactly that gap rather than closing the task as a pure duplicate.
