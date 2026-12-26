---
title: Backlog dispatch found the task at `busy` - GET /api/items/{id}/activity names the actor and channel, so a human move is told apart from an orchestrator marker
source: task 5813 backlog refinement session, 2026-10-18
type: pattern
date_integrated: 2026-10-18
tags: [live-status-guard, jengowork, backlog, activity-endpoint, busy]
relevance_to_jengo: the guard says stop when status >= refined; this gives the cheap check that tells you WHY it moved, and what to do with a long investigation that is now unwritable
---

# What happened
Dispatched on a BACKLOG task created one minute earlier (10:41:22Z). The first GET showed `backlog`. After ~35 minutes of read-only investigation, the re-check immediately before the description PUT returned `busy` (orderindex 8 >= refined's 2). `date_updated` was 74 s after creation, i.e. the move happened right at session start, not at the end.

# How the cause was found (one call)
`GET <internal-url>{id}/activity` (same Authorization header) returns the audit rows with `userName`, `fromLane`/`toLane`, `channel` and `viaApiKey`. Here: `moved backlog -> busy` by **the owner** through the "ChatGPT connector" API key at 10:42:37Z. `get_task_runs` (Jengo AGI MCP) showed only this refinement session as a run, so there was no second agent. `/api/items/{id}/history|transitions|events` are not routes (they return the SPA HTML with 200 - check the content type).

# Consequences
- A move made by the owner himself is a human decision (probably "work on this now"), not a mechanical promotion. The LIVE-STATUS GUARD applies in full: no description PUT, no status PUT, no ClickUp action; stdout carries the silent-exit phrase.
- Compare with the FIFTH branch (own-session auto-advance): there the comment-with-correction is allowed because nobody human decided the move. With a human actor the prompt's "take no ClickUp action" stands; the investigation goes to a knowledge note instead (see [[test-a client project-the hosting provider-migration-5813-source-facts-hidden-ties-and-draft-spec]]).
- Run the activity call at the START of a backlog session, not only before the PUT: it costs one request and would have saved the whole investigation, or at least made it a conscious bet.

# Rule of thumb
status >= refined at dispatch time or on re-check -> `GET /api/items/{id}/activity` first. Human actor -> exit per the guard. No activity rows past `created`/`assigned` and an orchestrator `viaApiKey` -> mechanical marker, use the FIFTH-branch comment route.
