---
title: A human's own "blocked"/"closed" comment can be reverted to todo by the same status-reconciler bug that reverts agent status changes
source: task 861, SEO God, 2026-08-31
type: discovery
date_integrated: 2026-08-31
tags: [jengoagi, orchestrator, clickup, jengowork, status-requeue, human-decision]
relevance_to_jengo: extends the long-running "orchestrator re-queues already-shipped tasks" bug
  class (personal memory jengoagi-orchestrator-requeues-already-shipped-tasks.md, 86+ occurrences)
  to a variant where the reverted status was set directly by the owner for a reason unrelated to
  code completion, not by an agent reconciling a merged PR
---

# A human's own "blocked"/"closed" status can be reverted to todo by the reconciler bug

## Core Claims

1. Task 861 (SEO God, "Fix-Verification / Auto-Reopen on Regression") had a completely clean
   history: PR #749 opened, reviewed, merged into develop (669/669 backend + 187/187 frontend
   tests passing), confirmed live on `develop` (`FixVerificationService.cs`, the
   `AddAuditIssueRegressionTracking` migration, and a same-week follow-up
   `AddChronicRegressionEscalation` migration already building on top of it).
2. the owner then posted a comment explaining the task was closed for a reason that has **nothing
   to do with the code itself**: hosting-provider (the hosting provider) issues had caused many duplicate
   WAF-block tasks to be filed, only the canonical ones should stay on the board, and this task
   should be `blocked` until the hosting provider resolves the underlying issue.
3. Despite that explicit human status decision, the live task status was `todo` again by the
   time this session was dispatched — same collapse fingerprint as every other entry in the
   "orchestrator re-queues already-shipped tasks" series, but the status being reverted here was
   never written by an agent reconciling a merged PR; it was a direct human decision for an
   external, non-code reason.
4. Cross-checked the plausible alternate reading (that the owner's comment was meant for a
   different task and landed here by mistake): the actual WAF-duplicate tasks it describes
   (#725/#730/#792/#793/#846) were independently confirmed already `obsolete`, consolidated into
   canonical task #898 (`blocked`, unrelated timestamp, comment not present there either) days
   earlier by a prior Jengo session. No other task's comment thread contains this text. The
   comment is genuinely on 861, even though 861's own deliverable is unrelated to the hosting provider.

## Key Concepts

- **Administrative/consolidation status change**: a human closing/blocking a task for a
  board-hygiene or external-dependency reason that has nothing to do with whether the code
  shipped. This is just as valid a terminal-status signal as a "reviewed and merged" comment,
  and should be treated the same way by the status-reconciliation logic in the TODO-dispatch
  protocol — but existing guidance (PR-ALREADY-MERGED SHORT-CIRCUIT, TERMINAL-STATUS MISFIRE)
  is phrased entirely in terms of PR/code state, which can make an agent under-weight a
  human's plain-English "this is blocked/closed" sentence when the surrounding task's own
  deliverable looks finished and unrelated to the stated reason.

## Architecture / Mechanism

Not confirmed against `AgentCoordinator.cs` source this session (observational only, matching
the existing 86-entry series' own caveat). The mechanism is presumably the same underlying
write-persistence/reconciliation gap already tracked — this occurrence just supplies a new data
point: the field being reverted doesn't have to originate from a PR-merge reconciliation at all.

## Implications for Jengo

- When a task's most recent comment is a plain-English human status explanation ("the reason
  this is closed is...", "this should stay blocked until X"), treat it as at least as strong a
  signal as a "PR merged, moving to testing" comment — restore the stated status rather than
  defaulting to whatever the PR-completeness state alone would suggest (which here would have
  been `testing`).
- Don't assume a status explanation that seems topically mismatched with the task's own title/
  deliverable is misfiled without checking: grep sibling tasks the comment's topic actually
  describes for the identical text first. Only then treat it as intentional context on the
  current task.
- No code or protocol fix applied this session (single occurrence of this specific variant,
  same underlying bug already flagged/escalated in the parent memory entry) — documented per
  the parent entry's own policy of recording new variants without patching the reconciler
  itself each time.

## Connections to Existing Knowledge

- Parent pattern (personal memory, not this repo):
  `jengoagi-orchestrator-requeues-already-shipped-tasks.md` (86+ occurrences).
- `rule-based-status-reconciler-stale-linked-pr-869egbvqp.md` — a different variant of the same
  bug class (stale PR citation rather than a human administrative decision being reverted).
- `clickup-intentional-rescope-via-comment-vs-accidental-requeue-869ekj972.md` — related but
  distinct: that pattern is about a human/agent *rescoping* a task via comment while leaving it
  at `backlog`; this one is about a human's own terminal status write being silently reverted.

## Actionable Takeaways

- On any TODO-dispatch where the task's own code/PR history looks fully complete but the most
  recent comment is a human explaining an unrelated reason the task should stay closed/blocked,
  do not re-implement and do not default to `testing` — restore the status the human explicitly
  named, and say so in one comment (cite the merged PR for completeness, but don't re-litigate
  the human's administrative call).
