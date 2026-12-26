---
title: A truncated-fragment task (empty description) is refined from its audit trail plus prior findings, then routed to needs input with a lettered proposal
source: task 3835 (JengoWork board 3, TaskManager), 2026-09-20, backlog refinement session
type: pattern
date_integrated: 2026-09-20
tags: [jengowork, taskmanager, refinement, needs-input, audit-trail, board-routing, payload-gotcha]
relevance_to_jengo: human-typed/dictated backlog items sometimes arrive cut off mid-sentence with no description; guessing a spec is worse than a cheap, evidence-backed question.
---

# Truncated-fragment backlog task: use the native audit trail, not the v2 task body

## What happened

Task 3835 arrived with title "sometimes tasks were ending up on the wrong boards in" (stops
mid-sentence), an empty description, no comments. Nothing in the text names where tasks go
astray, so no honest single spec exists.

## What was worth knowing

1. **`GET /api/items/{id}/activity` (native route, not part of the `/api/v2` compat layer) shows
   who created the task, in which lane, and every board move** (`detail` = "Board A -> Board B").
   The v2 `GET /task/{id}` body shows none of that. Here it revealed the task was created in
   the `draft` lane of the Password Manager board by the owner and hand-moved twice (-> "Test
   board voor LeadManager PoC" -> TaskManager) - the one concrete example of the reported
   symptom. `GET /api/items/{id}` itself returned non-JSON on this host; the activity route
   worked. Read the activity feed first for any task whose text is too thin to interpret.
2. **Prior findings already covered most candidate causes**, so the proposal could name real
   options instead of guessing: jengo-live-meeting whole-meeting board classification (task
   3036 finding, fix task 3049 already in `testing`), jengo-agi `/api/intake/task` having no
   per-call target list (task 364 finding), JengoWork v2 create cross-contamination (task
   3065 finding). Before drafting, list the board's and neighbouring boards' tasks by keyword
   (`classif|routing|wrong board|cross-contam`) - a fix may already be in flight.
3. **Routing per the "diagnostic fork blocked on the reporter's facts" rule**: conditional
   Done-when (first box = reporter names the path; last box = "if it is an already-fixed path,
   confirm live and close as covered"), one comment with options A-D + recommendation +
   one-letter question + the intent_confidence line, status `needs input`, intent_confidence 15.
4. **Sequencing confirmed working on this server (2026-09-20):** PUT name+description only (no
   value/effort) -> POST the proposal comment -> PUT `{"status":"needs input","intent_confidence":15}`
   -> then, as its own PUT, `{"value":8,"effort":5}`. The status stayed `needs input` after the
   value/effort PUT (no auto-advance to `refined`), re-GET clean.

## Gotcha caught before it shipped

A description payload built in a non-raw Python string containing `C:\projects\taskmanager`
silently turns `\t` into a TAB (and `\p` is only a SyntaxWarning, easy to skim past). It would
have been PUT to the live task as-is. Fix: use forward slashes for paths in payload text, and
assert `'\t' not in desc` (and `desc.isascii()`) before the PUT.

## Connections

- [[jengo-live-meeting-per-meeting-board-classification-misfiles-mixed-topic-action-items-3036]]
- [[jengo-agi-intake-task-endpoint-no-per-call-target-list]]
- [[jengowork-task-create-put-concurrent-cross-contamination]]
- [[refinement-diagnostic-fork-needs-reporter-facts-not-the owner-decision]]
