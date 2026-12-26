---
title: jengo-agi has zero code-level enforcement that a comment exists on any status change
source: JengoWork task 750 refinement (backlog -> refined), investigation via Explore agent
type: pattern
date_integrated: 2026-08-26
tags: [jengo-agi, status-gate, evidence-gate, orchestrator, refinement, taskmanager]
relevance_to_jengo: jengo-agi's OrchestrationService already has one status-keyed gate
  (the [F2.4] Evidence Gate). This finding documents a second, unrelated gap in the same
  area of the codebase that a future task/PR should close.
---

# No comment-existence check exists for any ClickUp/TaskManager status change

## Core Claim
jengo-agi enforces "post a comment when you change a task's status" purely through scattered
prose inside the `Build*TaskPrompt` methods (`AgentCoordinator.cs`) — there is no single
blanket instruction, and critically, **no code-level check anywhere** that verifies a comment
was actually posted alongside a status change. A dispatched agent can PUT any status with zero
comment and nothing catches it.

## Concrete Instance
JengoWork task 476 was moved to `needs input` with zero comments posted — confirmed live via
the API (`comments: []`). Investigation of `jengo-agi/Services/OrchestrationService.cs` found:
- `EnforcePostSessionStatusRulesAsync` / `EnforceMachineEvidenceGateAsync` (~line 866-1005) is
  the only server-side gate that exists, and it only fires for moves INTO `review`/`testing`
  (`MachineEvidenceGateStatuses` HashSet) — `needs input`, `blocked`, `backlog`, `todo`, etc. are
  completely outside its scope.
- Even where it does fire, it checks for an **attachment** (`HasAttachmentAsync`), not a
  comment. Comment-existence is never checked by any code path.
- Status-changing primitives (`ClickUpMonitor.SetTaskStatusAsync` / `JengoWorkMonitor.SetTaskStatusAsync`)
  and comment-posting primitives (`PostTaskCommentAsync`) are two entirely independent low-level
  calls with no shared wrapper forcing them to travel together — every call site (prompt-driven
  LLM action, or C# code like `TryReconcileMergedReviewAsync`/`AutoBlockTaskAsync`) decides
  independently whether to pair them.

## Distinction from the related, already-documented finding
[[review-status-gate-must-cover-every-path-into-gated-set-869efw36x]] documents a bug in the
SAME gate (`EnforcePostSessionStatusRulesAsync`) where an internal status transition bypasses
re-checking the attachment gate. That finding is about the *evidence/attachment* gate's own
internal coverage. This finding is different and broader: there is no comment-gate AT ALL, for
any status, gated or ungated. Both gaps live in the same function and could plausibly be closed
in the same future PR, but they are distinct bugs with distinct fixes.

## Implications for Jengo
Any future fix (tracked as JengoWork task 750, moved to `refined`) should extend
`EnforcePostSessionStatusRulesAsync` to detect ANY status change during a session — not just
into `review`/`testing` — and verify at least one new comment was posted in that window, reusing
the existing comment-list/post helpers already in `ClickUpMonitor.cs`/`JengoWorkMonitor.cs`.
This mirrors the Evidence Gate pattern but checks a different artifact (comment vs. attachment)
across a wider status set.

## Connections
- [[review-status-gate-must-cover-every-path-into-gated-set-869efw36x]] — sibling gap in the
  same function, different artifact (attachment coverage vs. comment existence).
- [[jengoagi-f24-machine-verification-gate-869efw36x-pr87-opened]] — the Evidence Gate's original
  implementation, which this future fix would extend rather than replace.
