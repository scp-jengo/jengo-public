---
title: Task 5722 (courses for Jengo + team wiki) - the wiki half was already planned in four tasks; only course-to-skill was new, so it went to needs input as an A/B/C proposal
source: JengoWork task 5722 (board 1, backlog refinement, 2026-10-17), meeting U3MC9M seq 149-156
type: decision-record
date_integrated: 2026-10-17
tags: [refinement, concept-ticket, jengoknowledge, team-wiki, skills, context-registry, needs-input, decision-proposal]
relevance_to_jengo: any meeting-extracted "concept" ticket that names a wiki/knowledge/skills idea - grep board 75 and the team-wiki tasks FIRST, because the same idea has usually been decided already in an earlier meeting
---

# 5722: "train Jengo with courses" + "one team wiki" - what was new and what was not

## What the ticket said
the owner, live in meeting U3MC9M (2026-10-17): courses should also exist for Jengo itself ("go to
a client project, take a course on this so we can do a task"); "that must be in skills"; and "one
board, one site for the whole team" with all knowledge in wiki format, Wikipedia-style.

## Findings (checked live on the board, not from the ticket text)
- The wiki half is NOT new. 3080 (todo, board 40) records the owner's 2026-09-09 decision: the team
  wiki is JengoKnowledge, no Notion/GitHub Wiki. 5044 adds links/history/search (blocked on 3080),
  4474 shares the UI (blocked), 4287 (done) already generates a provenance-aware wiki per project.
  Earlier note: team-wiki-tool-choice-jengoknowledge-wiki-backend-live-no-ui-host-cant-run-php-docker-wikis-3080.md
- The course half is the only new idea. Natural homes: the AI Context Registry (4866, testing: pointers
  "where should I look for X") for a light version, and the capability record in 5432 (needs input)
  for a heavy one. 4870 (feed the registry into AGI prompts) is obsolete, so an agent-side loader is
  a design item of its own.
- Skills today are plain markdown in jengo-system-private/skills, read on demand. Anything that lets
  wiki text steer agent behaviour is an instruction channel: only reviewed, versioned pages may
  load (skills/skill-hijacking-validation.md; 5432 review rule).
- No duplicate ticket exists (searched lists 1, 75, 40 for course/cursus/wiki/skill, created today).

## What I did
Rewrote title+description (English, 1917 chars), posted ONE needs-input comment with options
A (course = wiki section + registry pointer, effort ~8, recommended), B (course as first-class
object exporting a skill bundle, ~34, needs 5432), C (wiki only now), then moved to needs input.
Scores: value 21, effort 8, urgency 3, risk 20, intent_confidence 50.

## Mechanics confirmed (JengoWork)
- Order that worked and kept the task out of `refined`: PUT name+description only (no scores) ->
  POST the "What I need from you" comment -> PUT {"status":"needs input","intent_confidence":50}
  -> separate PUT {"value","effort","urgency","risk"}. The last PUT, on a needs-input task that
  already had a description, did NOT auto-advance it to refined.
- A `timeout`-less chain of curl + a recursive grep over the knowledge folder in one Bash call hit the
  120 s limit and was backgrounded; keep API calls and repo-wide greps in separate calls.

## Open for the owner
Reply A, B or C on 5722. Unanswered sub-questions: course = one-session read or lasting per-tenant
capability; audience Jengo only or also people (the Jengo Work course); is Wikipedia-style graph
editing a separate task.

## Connections
- [[team-wiki-tool-choice-jengoknowledge-wiki-backend-live-no-ui-host-cant-run-php-docker-wikis-3080]]
- [[jengoknowledge-jk-platform-state-plus-board-n-list-id-convention-4398]]
- [[jengoknowledge-context-registry-4870-agi-wiring-premise-wrong-dispatch-has-no-user-the owner-rejected]]
