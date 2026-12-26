---
title: Agent-authored task comments never pass through jengo-agi's comment chokepoint, so a "how Jengo writes comments" rule is a prompt rule first and a server guard second
source: JengoWork task 5581 BACKLOG refinement (TaskManager board 3), 2026-10-14
type: pattern
date_integrated: 2026-10-14
tags: [jengowork, taskmanager, jengo-agi, comments, prompts, task-links, refinement]
relevance_to_jengo: any future rule about the FORM of comments (language, task links, length) has to be placed where the comment is actually authored
---

# Where a comment-form rule has to live

## Core claim

Two different paths put text into a JengoWork task comment, and only one of them touches C# code:

1. **Service-posted comments** (gate notices, auto-block, branch reconciliation) go through
   `JengoWorkMonitor.PostTaskCommentAsync` in jengo-agi. That is a real chokepoint, and it already hosts a
   second-layer drift check (`OutboundLanguageGuard`, task 3075, warn-only).
2. **Agent-session comments** (the vast majority, and the ones people read) are written by the LLM and
   POSTed with `curl` straight to TaskManager (`POST /api/v2/task/{id}/comment`). jengo-agi never sees them.

So a rule such as "link other tasks instead of naming their numeric ID" (task 5581) cannot be enforced in
`PostTaskCommentAsync` alone. The primary fix is the shared prompt block `AgentCoordinator.ClickUpHumanStyle`
(every prompt includes it); the C# guard is only a drift signal for service-posted text.

## Facts worth remembering

- The code-built comments in jengo-agi almost never mention ANOTHER task; they cite their own task. The bare
  cross-task references ("blocked on 4798", "5415/5438") come from LLM-authored comments.
- TaskManager's read-only comment view (`TaskDetailPanel.tsx` -> `MarkdownEditor`, `editable={false}`) already
  turns `#<number>` into a title link (task 1523, client-side decoration). It does not catch "task 4798" or
  "5415/5438", and API, GitHub and WhatsApp readers see the raw number.
- Do NOT auto-rewrite `#N` server-side: the style block's own example is "PR #512", so PR numbers and task
  IDs share the notation.
- A task URL uses opaque PublicIds (`/board/<boardPublicId>/task/<publicId>`), not derivable from the numeric
  ID; the task GET returns it as `url`. The legacy `/board/<id>/task/<id>` form still resolves in `App.tsx`
  (`matchesRef`), which is what `TaskIntakeService` builds.

## How to apply

When refining or reviewing a "Jengo should write comments like X" task: put the rule in `ClickUpHumanStyle`
first, add a warn-only guard beside `OutboundLanguageGuard` second, and say explicitly in the spec that the
guard cannot see agent-session comments.
