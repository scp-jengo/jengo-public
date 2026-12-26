---
title: An unused i18n key is evidence a UI feature was planned but never wired up
source: JengoWork task 4355, jengo-live-meeting
type: pattern
date_integrated: 2026-09-29
tags: [refinement, investigation-technique, jengo-live-meeting, i18n, resolvable-fork]
relevance_to_jengo: reusable investigation technique + repo architecture note for jengo-live-meeting
---

# An unused i18n key is evidence a UI feature was planned but never wired up

## Core Claims

1. Task 4355 asked three things: where do Jengo Meet's action items live, do they become real
   JengoWork tasks, and can the user see which task an item became. A prior refinement session
   drafted a spec and an "OPEN QUESTIONS" section asking the owner to clarify whether this was a
   duplicate of task 4425 (a saved-meeting-page display regression), then left the task sitting
   at `backlog` (the intended `needs input` transition never actuated).
2. All three questions were answerable by code investigation, not by asking a human. Action items
   are proposals in a per-meeting `<transcript>.drafts.json` sidecar file; accepting one calls
   `fileDraftTask()` (`server.js`), which creates a REAL JengoWork task and stores
   `{taskId, url, boardId, filedAt}` back onto the item as `item.filedTask`.
   `backfill.ensureFresh()` mirrors this into an `extracted_item` DB table (`filed_task_url`) for
   cross-meeting aggregation. There is no competing/parallel task tracker.
3. The genuinely missing piece: `git grep filedTaskUrl` found exactly ONE render site
   (`public/js/pages.js` ~L911, the site-wide "Actions" page). `git grep proposals.viewTask`
   found the i18n STRING DEFINITION in `public/js/i18n.js` (`" → view task"`) but ZERO render call
   sites anywhere in the codebase. An i18n key that exists but is never referenced by any render
   code is strong, concrete evidence that a "show the linked task here too" feature (in this case,
   the per-meeting Proposals review list) was planned and even partially scaffolded, then never
   finished — not a hypothesis, a fact checkable in one grep.

## Key Concepts

- **Orphaned i18n key as feature-intent evidence**: in a codebase using a `t('some.key')` i18n
  helper, a key with a definition but zero call sites is a reliable signal that whatever UI text
  it was meant to label was never actually built (or was removed without removing the string).
  Cheap to check: grep the key literal across the whole frontend directory, not just where you
  expect it.
- **"Was this fully covered by task X?" is often a code question, not a the owner question.** The
  original refinement correctly noted the overlap risk with task 4425 but treated resolving it as
  requiring the owner's input. Reading both tasks' actual scope (4425 = restore ALL live-analysis
  sections on the saved page, a display regression; 4355 = show the filed-task LINK specifically,
  a feature that doesn't exist even when the section IS visible) resolved the overlap question
  definitively without asking anyone.

## Key Relations

- A stuck-at-`backlog` task whose OWN description says "awaiting the owner's clarification" is a
  claim to verify, same as any other prior-session claim — check whether the fork is actually
  code-resolvable before re-posting the same question or routing to `needs input`.

## Implications for Jengo

- When investigating "does feature X already work" in jengo-live-meeting (or any repo with a
  similar shared i18n table), grep both directions: the DATA the feature needs (does the backend
  already compute/store it?) and the RENDER site (does any frontend file actually consume it?).
  A gap between "backend already has this" and "frontend renders it in every place a user would
  expect" is the most common shape of a "clarify X" ticket in this repo.
- jengo-live-meeting's action-item architecture, for future reference: draft store (file) is the
  source of truth for the accept/reject workflow; `extracted_item` DB table is a read-optimized
  mirror for cross-meeting features (Actions page, People page, ask.js search) — same
  `backfill.ensureFresh()` re-derivation pattern already documented for `/api/past-meetings` in
  task 4343's own knowledge doc.

## Connections to Existing Knowledge

- `jengo-live-meeting-tenant-isolation-qa-charter-4343-close-fixture-gap-yourself.md` — same repo,
  same session block, same broader lesson: a stuck task's own framing of what it needs (a human
  decision, more test data) is a claim to verify via code, not inherit.

## Actionable Takeaways

- Before accepting a refinement task's own "needs the owner to clarify whether X overlaps Y" framing,
  read both tasks' actual scope and try to resolve it via a few targeted greps first.
- `grep` an i18n key across the WHOLE frontend (not just the file you expect it in) whenever a
  string suggests a feature ("view task", "open X") that isn't visibly present in the UI you're
  looking at — a definition-only hit is real evidence, not a dead end.
