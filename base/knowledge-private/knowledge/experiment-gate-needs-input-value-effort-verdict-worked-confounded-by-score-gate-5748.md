---
title: "Experiment 2026-09-01-clickup-refinement-needs-input-value-effort-storypoints: verdict worked, but a server gate and the dispatch prompt also force it (task 5748)"
source: JengoWork task 5748 (experiment-gate, backlog dispatch), 2026-10-18
type: pattern
date_integrated: 2026-10-18
tags: [experiment-gate, verdict-worked, clickup-refinement, needs-input, score-gate, confounded]
relevance_to_jengo: judge a skill rule by the live state of the tasks it should have affected (API), not by grepping transcripts for the PUT payload.
---

# Experiment 2026-09-01-clickup-refinement-needs-input-value-effort-storypoints: verdict `worked`

**Proposal:** `events/session.jsonl:524`: `skills/clickup-refinement.md` says refinement passes that end at
`needs input` still set Value/Effort/Story Points, so a later re-pick-up does not redo the estimation.

## Evidence

Backlog-refinement transcripts from 10-05 to 10-18 that moved a task to `needs input` cover 66 distinct tasks. Reading
them live from the TaskManager API: 65 of 66 have value and effort set (whatever their status now); of the 12 still in
`needs input`, 11 have value, effort and intent_confidence (the exception, 5392, is a scanner-filed task).

## Caveats

- Confounded: the dispatch prompt itself demands the scores before any move out of backlog, and the TaskManager score
  gate 422s the move without them, so the skill line is not the only cause. No pre-experiment baseline exists
  (transcripts start 09-17).
- A regex over transcript tool calls for the value/effort PUT gave false negatives for every session (payloads are built
  in scripts); the live API was the reliable source.

## Reuse

- Check the tasks' final state through the API when the expected effect is a field value.
- The verdict says the behaviour holds; it does not say the skill line is what holds it.
