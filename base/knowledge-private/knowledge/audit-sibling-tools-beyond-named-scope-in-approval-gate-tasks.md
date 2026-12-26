---
title: Auditing sibling tools beyond a task's named examples catches worse gaps
source: a client Insights task 869egnvnh (Timeline Entry chat approval gate)
type: pattern
date_integrated: 2026-08-11
tags: [code-review, approval-gate, ai-tool-safety, scope-audit, a client-platform]
relevance_to_jengo: Jengo implements "require human approval before AI writes data" tasks
  repeatedly across projects (a client chat tools, general assistant tool contexts, future
  agentic surfaces). This pattern generalizes to every such task.
---

# Auditing sibling tools beyond a task's named examples catches worse gaps

## Core Claims

1. A task's "Technical notes" often name 2-3 concrete files as *reuse examples* for a fix
   pattern, not as an exhaustive list of everything in scope. The task's own Done-when/problem
   description is usually worded more broadly than the technical notes' shortlist.
2. When a class of bug is "some tool-calling AI can mutate data without human confirmation",
   the fix must be applied to *every* tool in that category, not just the ones a bug report
   happened to notice or name.
3. The unlisted instance can be *more severe* than the named ones — worth actively looking for,
   not just fixing what's named and calling it done.

## Key Concepts

- **Named-example vs exhaustive-list drift**: task descriptions are written by a human noticing
  a specific symptom. They cite the file(s) that produced the symptom they saw. They do not
  necessarily audit the whole surface area the underlying bug class touches.
- **Severity gradient within one bug class**: "writes without confirmation" is not one flat
  bug — a tool that edits a still-Pending proposal's own draft data is a smaller blast radius
  than a tool that commits/applies a change to production. Both are instances of the same bug
  class; the second is worse.

## Architecture / Mechanism (what happened concretely)

Task 869egnvnh's technical notes named 3 chat tools to convert from direct-write to
stage-and-confirm: `UpdateFieldTool`, `DeduplicateFieldTool`, `DeleteChangeTool` (mirroring the
already-shipped `create_change_proposal` staging pattern). A worktree from a prior interrupted
session had already implemented exactly those 3, cleanly, with good tests.

Before finalizing, grepped `ChatToolRegistry.cs`'s tool-name → type map for the FULL tool
inventory instead of trusting the technical notes' list. Found 2 more:

- `UpdateScalarFieldTool` — corrects a single scalar field. This is literally the "correct"
  verb from the bug report's own "the AI can add, correct, deduplicate or delete extracted
  data immediately" sentence — the 4 verbs map almost 1:1 to `update_field` (add/restore),
  `update_scalar_field` (correct), `deduplicate_field` (deduplicate), `delete_change`
  (delete). The technical notes' shortlist simply dropped the 4th.
- `ApproveChangeTool` — called `ChangeTrackingService.ApproveChangeAsync` **directly**. This
  tool let the AI commit a Pending change straight to production data with *zero* human
  confirmation — worse than the other 4, which only ever edited a still-Pending change's own
  draft `ProposedData`. This is the purest possible instance of the bug the task reports, and
  it wasn't named anywhere in the ticket.

Both were converted to the same stage-via-`PendingChatActionService`/confirm-endpoint pattern
as the named 3.

## Implications for Jengo

On any task shaped like "gate class of tool/endpoint X so it requires human confirmation" or
"add validation/authorization to tool/endpoint X" where the task names 2-3 concrete examples:
before finalizing, **grep the tool/endpoint registry for the full inventory of that category**
(here: `ChatToolRegistry`'s tool-name map) and check every sibling against the same criterion
the task is fixing. Do not stop at "I fixed everything named in the ticket." A worse, unnamed
instance can exist right next to the named ones and would otherwise ship unfixed in the same PR
that claims to have closed the bug class.

This is a specific instance of the general Non-Neglect principle (Seven Principles, #7 — "am I
ignoring something that depends on this decision?") applied at code-review time: the *category*
of the fix, not just the literal file list, defines the scope.

## Connections to Existing Knowledge

- [[stale-comment-claiming-shared-content-locates-missing-wiring]] — same instinct (grep the
  actual registry/call sites rather than trusting a comment or ticket's own summary) applied to
  a different symptom (missing wiring vs. missing gate coverage).
- Relates to the general "technical notes are a starting point, not a spec" pattern seen
  elsewhere in a client Insights refinement sessions (technical notes going stale by
  implementation time — see refinement-technical-notes-stale-by-implementation-time).

## Actionable Takeaways

- When a task's technical notes name N specific files/tools as the fix targets for a category
  of bug, grep the actual registry (DI registration, tool-name map, route table) for the
  category's *full* membership before finalizing the PR.
- Rank findings by blast radius, not just by whether they were named: "applies directly to
  production with no confirmation" outranks "edits its own still-draft data" even though both
  are the same bug class.
- Document the audit in the PR body and ClickUp comment explicitly — reviewers should know the
  scope was actively verified, not just copied from the ticket.
