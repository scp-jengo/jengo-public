---
title: Cross-task dependency unblock audit trail lives on the BLOCKING task's comments, not the blocked task's
source: task 780 (SEO God, VelocityGuardService enforcement), 2026-08-27
type: pattern
date_integrated: 2026-08-27
tags: [clickup, jengowork, orchestration, cross-task-dependency, review-protocol, stacked-work]
relevance_to_jengo: confirms a recurring, non-obvious shape in this JengoWork/ClickUp system — when task A is explicitly blocked on task B landing first, the actual unblock action (and its confirming comment) is frequently recorded entirely on task B's own thread, never appended to task A's. A reviewer who reads only task A's comments sees a stale "still blocked" narrative even though the live status already reflects the unblock.
---

# Cross-task dependency unblock audit trail on the blocking task, not the blocked task

## Core Claims

1. Task 780 (SEO God) had its PR #721 explicitly held as a DRAFT with a "DO-NOT-MERGE-ALONE"
   note, blocked on task 784 (a sibling policy fix) landing first. The last comment on task
   780's own thread (id 2715) says exactly this: "...whoever lands 784 marks #721 ready and
   moves this task to review for re-review of the batch fix."
2. Task 784 later shipped (PR #730 merged). The session that merged it *also* performed the
   unblock actions for task 780 — `gh pr ready 721`, removed the DO-NOT-MERGE-ALONE note, and
   PUT task 780's status to `review` — but wrote the confirming narrative ("marked PR #721
   ready ... moved task 780 to review") only as a comment on task **784**, never as a comment
   on task **780** itself.
3. Result: fetching task 780's own comment history in isolation shows a thread that dead-ends
   at "held as draft, blocked" with no visible resolution — even though the live `status` field
   (`review`) and the live PR state (`isDraft: false`) both already reflect that the block was
   lifted. Only cross-checking the cited blocking task's (784's) comments explains the gap.

## Key Concepts

- **Blocking-task-owned unblock comment**: the session that does the actual unblocking work
  (merging the dependency, flipping the sibling PR to ready, changing the sibling task's
  status) is working task B's dispatch, not task A's — so it naturally writes its own
  completion narrative under task B, and treats the cross-task actions on task A as
  mechanical follow-through rather than something needing its own comment on A.
- This is **not** comment contamination (see
  `clickup-comment-cross-task-contamination-plus-unlanded-status-put.md` — wrong text landing
  on the wrong task via a shared-tmp-file race) and **not** an unlanded status PUT (the PUT
  here genuinely landed, confirmed live). It's a distinct, benign-but-confusing shape: correct
  actions, correct task IDs, just the explanatory comment parked on the sibling.

## Key Relations

- A task's own comment thread ending in "blocked on task N" is not proof the block is still
  live — the live `status` GET is authoritative, exactly as the existing LIVE-STATUS GUARD
  protocol step already mandates. This case is a confirming instance of why that guard exists,
  not a new gap in it.
- When a task's last comment names a specific blocking task ID, and the live status has since
  moved past what that comment describes, the resolution narrative is very likely to be found
  by fetching the BLOCKING task's own comments, not by re-reading task A's thread more closely.

## Architecture / Mechanism

Two tasks sharing one PR's fate (784 fixes a policy bug that 780's PR depends on before it can
ship) are still two independent ClickUp/JengoWork objects with two independent comment
streams. Nothing in the API or the orchestration prompts cross-posts a status-changing action
on task A into task A's own thread when the session doing the work is dispatched against task
B. The two threads only reunite for a reader who explicitly follows the cited task ID.

## Implications for Jengo

- This session's live-status check (GET task 780 → `review`, matching dispatch) and the
  gh pr view check (isDraft: false, mergeable after a fresh merge) were sufficient to catch
  the real state without needing task 784's comments at all — but had live status *not*
  already matched dispatch (e.g. if this session had been dispatched while 780 was still
  `todo`/`blocked`), the correct next move would be exactly what the GENERALIZED
  "VERDICT NEVER ACTUATED" check already prescribes: check the cited blocking task's own
  thread for the resolution before concluding anything.
- No protocol change needed — the existing review-protocol steps already handle this
  correctly by leading with a live status GET rather than trusting comment narrative alone.
  This doc exists so a future session recognizes the shape immediately instead of spending a
  cycle confused about why task A's own thread looks stale.

## Connections to Existing Knowledge

- `jengo-knowledge-private/knowledge/clickup-comment-cross-task-contamination-plus-unlanded-status-put.md`
  — adjacent but distinct failure class (wrong-task delivery / silently-failed PUT); this doc's
  case is neither.
- `jengo-knowledge-private/knowledge/orchestrator-review-status-reque-loop.md` — the
  GENERALIZED "VERDICT NEVER ACTUATED" check this pattern is a clean instance of.
- `jengo-knowledge-private/knowledge/stacked-pr-base-deleted-auto-close-recovery.md` — another
  case of one task's session correctly reaching into a sibling task's territory to unblock
  dependent work; same "crossing scope is fine when re-verified live" reasoning applies here
  in reverse (the crossing already happened correctly, before this session started).

## Actionable Takeaways

- When a task's own comment thread ends in "blocked on task N, whoever lands N does X", don't
  stop at re-reading that thread for a resolution that isn't there — go check task N's own
  comments directly; the unblock confirmation is very likely written there, not here.
- Always trust the live status GET over the last comment's narrative when they disagree; this
  case is a clean, confirmed example of exactly that gap in the wild.
