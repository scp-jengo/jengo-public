---
title: Duplicate-Ticket Resolution Must Sweep For ALL Siblings, Not Just The One Found
source: JengoWork tasks 777/778/779 (SEO God board), 2026-08-26
type: pattern
date_integrated: 2026-08-26
tags: [duplicate-ticket, clickup, taskmanager, orchestration-loop, board-scan]
relevance_to_jengo: closes a gap in the existing duplicate-ticket family of protocols — finding ONE duplicate and marking it is not the same as finding ALL duplicates
---

# Duplicate-Ticket Resolution Must Sweep For ALL Siblings

## Core Claims

1. When a session resolving a task discovers ONE sibling duplicate ticket and marks it
   as a duplicate, that is not proof no further duplicates exist — a third (or Nth)
   identical ticket can exist under a completely unrelated ID with zero cross-reference.
2. The existing duplicate-detection family (see Connections below) is written from the
   perspective of the session that is ABOUT to implement — "before you implement, check
   if this is already done elsewhere." None of them are written from the perspective of
   the session that just FOUND a duplicate — "before you finish, check if there are MORE
   duplicates of this same request."
3. A single `gh pr list --search <id>` / comment-scan against the ONE sibling ID a human
   or agent happened to mention is a narrow check — it proves that specific pair is
   resolved, not that the whole board is clean of this request.

## Evidence

Task 779 ("Audit external CMS write paths (Shopify/Medusa/Payload) for velocity guard
coverage", SEO God board) shipped the real work (PR #711) and, in its closing comment,
correctly identified task 778 as "a word-for-word duplicate of this ticket" and pointed
it here rather than doing the work twice. That resolution was itself correct and
well-executed — matching the DIFFERENT-ID DUPLICATE TICKET / DUPLICATE-SIBLING-TICKET
protocols already in the prompt.

But task 777 — a THIRD ticket with the exact same title and description, word for word —
was never checked. It sat at `todo` with 0 comments and re-queued normally, only getting
caught when it happened to be dispatched and its own Step 0 investigation (worktree scan
across the whole repo, `git worktree list`) surfaced the `seo-god-779` worktree containing
the completed audit doc.

Had 777 never been dispatched, or had its own investigation been shallower (e.g. only
grepping `git worktree list` for its own ID "777", which wouldn't have matched a worktree
named for 779 either — the actual catch here came from reading the FULL unfiltered
worktree listing, not an ID-scoped grep), this duplicate could have sat unresolved
indefinitely, periodically re-queuing and burning a full session's worth of investigation
each time.

## Key Relations

- Marking ONE duplicate as duplicate does NOT imply the request has been fully
  deduplicated across the board.
- A full list-name sweep (`GET /list/<listId>/task`, grep names for the same distinctive
  nouns) is cheap (one API call) relative to the cost of a future session re-discovering
  the same gap from scratch.
- The existing 5f (CROSS-TASK-TRACKER SIBLING-DUPLICATE BOARD SCAN) protocol already
  prescribes this exact board-wide name sweep — but only for the session about to
  implement, checking whether ITS OWN task is a duplicate. It does not yet prescribe the
  same sweep for the session that just resolved a duplicate pair, checking whether OTHER
  tickets for the same request also exist.

## Implications for Jengo

When a session's closing comment on any task says "X is a duplicate of this, pointed
there instead of redoing the work" — that session should, before finishing, run ONE
additional cheap check: list the full board/list and grep task names for the same
distinctive nouns as the resolved title. Any further match should be resolved the same
way (comment + `blocked` status) in the SAME session, rather than left for a future
dispatch to rediscover. This turns an O(n) per-duplicate-ticket discovery cost (each
sibling found independently, each burning a full Step 0 investigation) into O(1) —
one board sweep catches the whole cluster at once.

## Connections to Existing Knowledge

- `knowledge/duplicate-ticket-different-id-active-wip-worktree-full-listing-scan.md`
- `knowledge/duplicate-ticket-near-identical-id-feature-shipped-under-sibling-task.md`
- `knowledge/duplicate-ticket-cross-tracker-sibling-task-needs-input-not-propagated.md`
- The AGI prompt's own step 4f / 5d / 5f families in `AgentCoordinator.cs`
  (`BuildTodoTaskPrompt`) — all written for the pre-implementation side of this problem;
  this doc covers the post-resolution side.

## Actionable Takeaways

- When closing a task with "marked X as duplicate," always also run the board-wide name
  sweep once, and resolve every match found, not just the one that prompted the check.
- Consider adding one sentence to `BuildTodoTaskPrompt`'s duplicate-ticket guidance (steps
  4f/5d/5f) instructing the SAME sweep at resolution time, not only at dispatch time —
  deferred here to keep this session's change scope narrow (docs-only task); worth picking
  up as a small follow-up if this pattern recurs a second time.
