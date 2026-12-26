---
title: JengoWork task status can silently revert from feedback back to todo after ~11 days with zero comment
source: task 473 (Jengo AGI board, "Flag projects with no automatic database/upload backups")
type: discovery
date_integrated: 2026-08-30
tags: [jengoagi, jengowork, orchestrator, status-requeue, feedback-status, stale-reconciler]
relevance_to_jengo: a third confirmed mechanism in the long-running "orchestrator re-queues
  already-shipped tasks" bug class (jengo-knowledge-private memory:
  jengoagi-orchestrator-requeues-already-shipped-tasks.md, 85+ occurrences). Distinct from the
  write-persistence-race theory and from rule-based-status-reconciler-stale-linked-pr-869egbvqp.md
  (stale PR *citation* on a multi-round task) — this occurrence has no [RULE-BASED]/watchdog
  comment at all, and the status that reverted was `feedback`, not `review`/`testing`.
---

# JengoWork task status can silently revert from feedback back to todo after ~11 days

## Core Claims

1. Task 473 was fully implemented, reviewed, merged (PR #95, 2026-08-18 14:55 UTC), and
   independently re-verified in the same session — all three comments landed within ~90
   minutes of each other on 2026-08-18. The final comment explicitly said "this board blocks
   agents from setting status to testing directly, so I moved it to feedback instead."
2. `date_updated` on the live task record shows 2026-08-29 23:22 UTC — ~11 days after the
   last comment — with **no new comment anywhere in the thread** explaining what changed at
   that timestamp.
3. When this TODO dispatch fetched the task fresh (2026-08-30), `status.status` read `todo`,
   not `feedback`. Something reset it during that 11-day gap, silently.
4. This is a different shape from `rule-based-status-reconciler-stale-linked-pr-869egbvqp.md`:
   that occurrence had a live `[RULE-BASED]` comment citing a stale PR number as its (wrong)
   evidence. Here there is no reconciler comment of any kind — the status change left no trace
   in the comment thread at all, only the bare `date_updated` timestamp as evidence something
   touched the record.

## Key Concepts

- **Feedback status**: the fallback status an agent uses when the board's status set blocks
  direct agent writes to `testing` (this was true for board 1 / Jengo AGI as of 2026-08-18,
  per the session-notes in this exact prompt; superseded 2026-08-22 per
  `jengowork-testing-status-server-blocked-review-is-ceiling.md` — `testing` is now
  agent-settable directly on JengoWork). A task class specifically worth checking for this
  revert pattern: any task moved to `feedback` before 2026-08-22, since testing-status gating
  changed underneath it mid-flight.
- **Silent status revert**: unlike the stale-PR-citation case, there is no artifact (comment,
  watchdog note) marking the moment of reversion — only inferable from `date_updated` jumping
  without a matching comment.

## Architecture / Mechanism

Not confirmed against source — two plausible mechanisms, both consistent with the evidence:
1. A periodic housekeeping/reconciliation job that treats any non-terminal status
   (`feedback` is not `testing`/`done`/`closed`) as re-queueable after some idle threshold,
   resetting it to `todo` for redispatch, without posting an explanatory comment.
2. A leftover effect of the 2026-08-18→2026-08-22 status-permission change itself: `feedback`
   was set back when `testing` was blocked; once the block lifted, a migration/normalization
   pass may have reset any task still sitting in the now-obsolete `feedback` fallback state
   back to `todo` rather than promoting it to the now-available `testing`.

## Implications for Jengo

- The existing PR-ALREADY-MERGED SHORT-CIRCUIT protocol handled this correctly without any
  change needed: re-verify the merged PR and the live code on the base branch first, and if
  everything is confirmed intact, reconcile status forward (here: straight to `testing`,
  since that's now agent-settable) rather than re-implementing. This occurrence is a clean
  confirmation that the protocol's routing table already covers a `feedback`→`todo` misfire
  the same way it covers a `review`/`testing`→`todo` one — no prompt change required.
- Worth flagging to the owner only if this recurs on tasks whose last-set status was `feedback`
  specifically (not `review`/`testing`) — would suggest the 2026-08-18/2026-08-22 permission
  transition left a cleanup job that mishandles the old fallback status, distinct from the
  already-escalated general re-queue bug.

## Connections to Existing Knowledge

- Parent pattern: `jengoagi-orchestrator-requeues-already-shipped-tasks` (personal memory,
  85+ occurrences).
- Sibling mechanism: `rule-based-status-reconciler-stale-linked-pr-869egbvqp.md` (stale PR
  citation, has a comment trail; this one has none).
- Status-permission context: `jengowork-testing-status-server-blocked-review-is-ceiling.md`
  (personal memory) — the `feedback`-as-fallback convention this task used is now obsolete;
  `testing` is directly agent-settable on JengoWork as of 2026-08-22.

## Actionable Takeaways

- On any TODO dispatch where the task's own comment history shows a terminal-looking
  conclusion (merged PR, explicit "moving to X") but the live status is `todo` with a large
  gap (days, not hours) between the last comment's timestamp and `date_updated`, suspect a
  silent status revert rather than a fresh, never-actioned task — re-verify the cited PR/merge
  first (per the existing PR-ALREADY-MERGED SHORT-CIRCUIT protocol) before doing any
  implementation work.
