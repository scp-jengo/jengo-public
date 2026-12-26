---
title: JengoWork task 3436 duplicated already-shipped self-assign/unassign (869efnhaz/869efqfd4) — plus 6 orphaned legacy assignments found
source: JengoWork task 3436 (TaskManager board 3, 2026-09-15)
type: pattern
date_integrated: 2026-09-15
tags: [jengowork, jengo-agi, clickup, self-assignment, duplicate-ticket, orphaned-state]
relevance_to_jengo: a bare-title, status-"draft" ticket asking for functionality that already exists — resolved by live-log verification instead of a code change, and surfaced real stale state left behind by a feature that predates the mechanism
---

# JengoWork task 3436: duplicate ticket for already-shipped self-assign/unassign

## Core Claims

1. Task 3436 ("When a task is being currently worked on by Jengo using the Start Jengo button
   ... must also be assigned to Jengo ... unassigned again when jengo-agi is finished") asks for
   exactly what [[clickup-self-assignment-dispatch-lock-869efnhaz]] already implemented for
   ClickUp and JengoWork ports (869efqfd4/d9bab81/ed25e3c) already carried forward. No code
   change was needed.
2. The "Start Jengo" button path (TaskManager `TaskChatController.Dispatch` → jengo-agi
   `POST /api/tasks/dispatch`, `Program.cs:2117`) sets `WorkItem.Type` to `ClickUpTask_TODO`/
   `_REVIEW`/`_BACKLOG` — identical to the polling dispatch path — so `AgentCoordinator.
   SpawnAgentAsync`'s `isClickUpWork` gate (`AgentCoordinator.cs:823`) covers it automatically.
   There is no separate code path for "button-triggered" vs. "poller-triggered" self-assignment.
3. Live production log evidence (jengo-agi `logs/startup-20260913-160509.out.txt`, current at
   time of writing) shows matched `Self-assigned task X` / `Removed self-assignment from task X`
   pairs for recent tasks (1456, 3381, 3382) — the mechanism is actively working, not just
   correct-looking in source.
4. A JengoWork task's own live assignee state can itself be evidence: task 3436 showed
   "Jengo" (user id 2) as its assignee the moment this TODO-dispatch session picked it up —
   real-time proof of `OnWorkPickedUp` firing for THIS exact task.
5. Despite the mechanism working correctly today, 6 old tasks on TaskManager board 3
   (717, 1525, 1529, 1569, 1575, 1737 — all `done`/`acceptance`, terminal human-owned lanes)
   were still showing "Jengo" as an orphaned assignee. These predate the JengoWork port of the
   self-assign feature and were never cleaned up retroactively — not a live bug, just residue.

## Key Concepts

- **Duplicate-ticket-for-shipped-feature, no PR trail**: unlike the "5d"/"5f" duplicate patterns
  in AgentCoordinator's TODO-dispatch prompt (which find a sibling *ticket* or *PR*), this one has
  no ticket or PR to find at all — the feature shipped years earlier under unrelated task IDs with
  no textual link. The only way to recognize it is reading the current code + live logs and
  matching them against the request, not any keyword/ID search.
- **Status "draft" as a signal**: TaskManager/JengoWork's status list has `draft` at orderindex 0,
  even before `backlog`. A bare-title, empty-description, zero-comment task at `draft` reads like
  a raw dictated note that was never refined — consistent with someone requesting a feature
  without checking whether it already exists.
- **Live-log verification as evidence for "already implemented"**: grepping the currently-running
  jengo-agi process's own startup log for the exact emoji-tagged messages
  (`Self-assigned task`/`Removed self-assignment from task`) is stronger evidence than reading the
  code alone — it proves the code path executes in production, not just that it compiles/reads
  correctly.

## Architecture / Mechanism

No new mechanism — see [[clickup-self-assignment-dispatch-lock-869efnhaz]] for the full
`OnWorkPickedUp`/`OnWorkFinished` → `JengoWorkMonitor.AddSelfAssigneeAsync`/
`RemoveSelfAssigneeAsync` chain. The only new wiring confirmed here: the on-demand
`/api/tasks/dispatch` endpoint (added later, for TaskManager's "Start Jengo now" button, JengoWork
task 476/jengo-agi task 888) reuses the exact same `SpawnAgentAsync` entry point and
`isClickUpWork` gate as the polling path — no special-casing needed or present.

## Implications for Jengo

- Before implementing a "please add X" ticket with a suspiciously generic/self-evident title,
  check for LIVE runtime evidence (logs, the ticket's own current assignee/state) that X might
  already be happening — not just a code/PR/comment search. A feature can be fully shipped with
  zero textual trace connecting it to a later duplicate request.
- When a "this already exists" resolution is reached, look one step further: is there stale
  STATE (not code) left over from before the feature existed, that would explain why someone
  filed the ticket in the first place? Cleaning that up (here: 6 orphaned assignee fields) turns
  a bare "won't do" into a resolution that actually addresses what likely prompted the report.

## Connections to Existing Knowledge

- [[clickup-self-assignment-dispatch-lock-869efnhaz]] — the original ClickUp implementation this
  ticket duplicates.
- Related family: `phased-roadmap-comment-merged-phases-never-linked-back-to-clickup.md`,
  `duplicate-ticket-near-identical-id-feature-shipped-under-sibling-task.md` — same underlying
  problem (shipped work with no textual link back to the ticket asking for it), different
  detection technique each time (git log, PR search, or here, live production logs + a task's
  own current field state).

## Actionable Takeaways

- Added to the TODO-dispatch playbook mentally: for a task requesting an operational/dispatch
  behavior on jengo-agi itself, grep the CURRENT jengo-agi startup log for matching log lines
  before assuming a code change is needed.
- Task 3436 routed to `testing` with implementation_confidence=92, review_confidence=90, a
  ClickUp comment citing file:line + live evidence, and no PR (no code change).
