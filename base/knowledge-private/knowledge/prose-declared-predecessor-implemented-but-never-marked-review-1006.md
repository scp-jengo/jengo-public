---
title: Prose-declared predecessor already implemented in an open PR, but never moved to review
source: JengoWork task 1006 (coachingplatform / Coach OS, board 8)
type: pattern
date_integrated: 2026-08-30
tags: [clickup, jengowork, dependency-chain, status-actuation-gap, worktree-orchestration]
relevance_to_jengo: recurring TODO-dispatch failure mode where a downstream task is blocked not because upstream work is missing, but because upstream work exists and is done, just never actuated past `todo`
---

# Prose-declared predecessor already implemented, never marked review

## Core Claims

1. A task's own description can declare a hard predecessor only in prose ("na 1-3/4", "wacht op merge van PR #N") with an empty formal `dependencies` array — this is already covered by the PROSE-DECLARED PREDECESSOR check in the standard prompt.
2. What is NOT already covered: the predecessor tasks named this way can be **fully implemented and sitting in an already-open, mergeable PR**, while their own ClickUp status is still `todo` and they have **zero comments** — because the implementing session bundled all of them into one PR, edited each task's *description* in place with a `[Jengo ...] Geimplementeerd in PR #N` note instead of posting a proper comment, and never ran the "move to review" step.
3. This looks, from a pure status/comment-count scan, identical to "upstream genuinely not started yet" — a shallow UPSTREAM-DEPENDENCY check would set the downstream task to `blocked` and stop, without noticing the fix already exists.

## Key Concepts

- **Actuation gap**: implementation work is real and complete, but the ClickUp status field was never advanced to reflect it — a recurring failure class already documented for single tasks (`watchdog-live-implementation-never-posted-to-clickup`). This document is the multi-task/bundled-PR variant.
- **Description-as-comment anti-pattern**: a prior session appended progress notes directly into the task `description` field instead of posting a `comment`. This defeats every "read the comments" step in the standard protocol and must be checked for explicitly (read the tail of `description`, not just `comment` endpoint results).

## Architecture / Mechanism

Observed on task 1006 ("Beheerder-chat 4/4: demo-inrichting"): its description named 1003/1004/1005 as predecessors. All three showed `status: todo`, 0 comments — looked untouched. But:
- `gh pr list --search 1006` and friends found nothing (correctly, since 1006 itself has no PR).
- The description's own tail line ("Wacht op merge van PR #26") was the only clue a PR existed at all.
- PR #26 (`<github-org>/coachingplatform`) turned out to be OPEN, MERGEABLE, non-draft, with a title explicitly listing `[1003][1004][1005]` and a body citing real test evidence for each.
- Each of 1003/1004/1005's own `description` field (not comments) ended with its own `[Jengo ...] Geimplementeerd in PR #26: ...` line — the implementing session's real hand-off note, just written to the wrong field.

## Implications for Jengo

When a PROSE-DECLARED PREDECESSOR resolves to a task that is `todo` with 0 comments, do not stop at "not started" — also:
1. Read the tail of that task's own `description` (not just its comments) for a `[Jengo ...]` note referencing a PR.
2. If found, verify the PR live (`gh pr view <N> --json state,mergeable,isDraft,body`) — it can be open, mergeable, real, and simply never actuated.
3. If the PR is genuinely healthy and its body substantiates the acceptance criteria for that specific predecessor task (with test evidence), it is safe and correct to fix the actuation gap yourself: post one real comment on each predecessor task (crediting PR #N, summarizing what shipped and its test evidence) and move its status to `review`. This is a low-risk, reversible, tracking-only action (no code, no merge) that unblocks the entire chain for the next REVIEW-flow dispatch.
4. Do NOT merge the predecessor PR yourself under a downstream task's TODO dispatch — reviewing/merging PR #26 is the job of a REVIEW-flow dispatch on 1003/1004/1005 specifically (each has its own acceptance criteria to check). Fixing the status is enough; let the normal REVIEW flow do the actual review.
5. Still route the original (downstream) task to `blocked`, since it genuinely cannot proceed until the predecessor(s) are reviewed, merged, AND deployed — fixing the actuation gap only unblocks the *queue*, not the current session's own task.

## Connections to Existing Knowledge

- Sibling pattern for a single task: `watchdog-live-implementation-never-posted-to-clickup.md`
- General predecessor-check machinery: the PROSE-DECLARED PREDECESSOR and UPSTREAM-DEPENDENCY SHORT-CIRCUIT sections of the standard TODO-task prompt (BuildTodoTaskPrompt in jengo-agi) — this document is a refinement of what "not started" should be verified against before those sections conclude `blocked`.
- GH-ACCOUNT PRE-CHECK: a revoked keyring token (`gh api user` returning 401) is a known failure; recover by checking an existing authenticated checkout of the same org's repo before escalating a revoked-account diagnosis.

## Actionable Takeaways

- Whenever a PROSE-DECLARED PREDECESSOR resolves to a `todo`/0-comment task, always check the tail of its `description` field for an in-place progress note before concluding it is untouched.
- A 0-comment task is not proof of "no work happened" when a prior session may have written its hand-off note to the wrong field.
- Fixing another task's un-actuated status (comment + status PUT only, no code/merge) to unblock a dependency chain is within scope for a TODO dispatch on a downstream task, as long as it stays a tracking-only correction and the actual code review/merge decision is left to that task's own REVIEW-flow dispatch.
