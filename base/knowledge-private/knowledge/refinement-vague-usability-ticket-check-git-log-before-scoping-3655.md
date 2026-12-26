---
title: Vague "make X more usable" backlog tickets need a git-log check before scoping Done-when items
source: TaskManager task 3655 refinement session
type: pattern
date_integrated: 2026-09-18
tags: [clickup-refinement, taskmanager, scoping, git-log, ux]
relevance_to_jengo: prevents re-specifying already-shipped work when refining a one-line, zero-context usability ticket
---

# Vague usability ticket -> check git log before scoping

## Core Claims
1. A backlog ticket with a title like "make the task details editor more usable" and no
   description/comments gives no signal about which usability gaps the requester actually
   meant, or which gaps are already fixed.
2. A component with a long history of prior UX work (autosave, mobile responsiveness, rich
   text editing, etc.) can look, on a fresh code read alone, like it still has all of those
   problems if you don't check whether they were already solved.
3. `git log --oneline --all --grep=<ComponentName>` (and a plain skim of the file's own
   recent history) surfaces this in seconds and is cheap enough to run before drafting any
   Done-when list, not just when something looks suspicious.

## Key Concepts
- **Fresh-read scoping trap**: inferring acceptance criteria purely from a component's
  current code shape, without checking whether recent commits already closed the obvious
  gaps in that shape.
- **Remaining-gap framing**: once prior work is known, scope the new ticket only around
  what's left, and name the already-solved items explicitly in Technical notes so a reviewer
  doesn't wonder why they weren't included.

## Architecture / Mechanism
On task 3655 (TaskManager, `TaskDetailPanel.tsx`/`TaskEditor.tsx`/`BatchReview.tsx`), an
Explore pass over the code alone would have flagged autosave-loses-changes, no mobile
support, and a plain-textarea description editor as candidate gaps — all three were already
shipped (tasks 1141, 1333, 799 respectively, confirmed via `git log`). The git-log check
redirected the actual scope to genuinely open gaps: native `confirm()` popups instead of the
app's styled dialog, no keyboard shortcuts, a save-status indicator that can scroll out of
view, and an undifferentiated field list mixing core and AI/automation-only fields.

## Implications for Jengo
- For any refinement pass on a UI/UX-shaped ticket, run a component-name git-log grep
  (`git log --oneline --all --grep=<Component>`) as a standard early step, before or
  alongside the Explore agent's code read — not just when the ticket looks like it might be
  stale.
- When drafting the description's hard-capped (2485 char) Definition of Ready, budget length
  from the first draft (aim for ~1800-2200 chars) rather than writing a full first pass and
  iteratively shrinking it in 5-6 rounds — the shrink-and-recheck loop cost several
  round-trips this session for no benefit over just writing tighter the first time.

## Connections to Existing Knowledge
General refinement-skill pattern, applicable beyond TaskManager to any component-refactor
history check during backlog refinement (`jengo-system-private/skills/clickup-refinement.md`
Phase 2 codebase analysis step).
