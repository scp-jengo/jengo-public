---
name: sinema-3115-narration-building-block-reverse-predecessor-lookup
description: Refining Sinema task 3115 (narration building block) — an already-refined sibling ticket's own Technical notes answered the predecessor-chain question for free; also a 5th same-board instance of stage-mismatched score-field debris.
metadata:
  type: project
---

Task 3115 ("Narration service for deck video") is another of the ~14 siblings split from
`docs/agent-sessions.md` (see [[sinema-design-doc-split-into-sibling-tasks-check-titles-before-scoping-3155]]).
Two things worth keeping.

## Finding 1: an already-refined sibling can answer your predecessor question without you investigating it yourself

3115's own description gave no hint about whether it had hard predecessors (3109 session
runtime, 3111 tool surface, 3152 dispatch bridge — all plausible-sounding blockers for anything
under the agent-session track). Rather than re-deriving this from scratch, fetching sibling
3114 (the `document-to-deck` recipe, already `refined`) answered it directly: 3114's own
"Done when" lists its HARD PREDECESSORS explicitly, and 3115 is one of them — with the note
"3115 covers narration/timing/SRT/loudnorm - consume, don't rebuild." A task that is itself a
named predecessor of something else is, by construction, upstream — safe to treat as having no
predecessors of its OWN unless something else independently says so. Confirmed via a live-repo
check that no session/tool-surface code exists yet at all (grepped `jengo-agi` and this repo for
`AgentSession`, `probe_media`, `edge-tts` — zero hits outside the doc), so 3115 was written as
a standalone script, buildable and testable today with zero coupling to the unbuilt session
runtime.

**Takeaway:** when refining one ticket from a design-doc-split family, checking an
ALREADY-REFINED sibling's own Technical notes / Done-when for a mention of your ticket's number
is a cheap way to inherit predecessor-chain analysis someone already did, instead of
re-deriving the whole dependency graph solo. Complements
[[sinema-design-doc-split-into-sibling-tasks-check-titles-before-scoping-3155]] (which is about
not duplicating a sibling's SCOPE) with the mirror move: using a sibling to settle your own
ticket's DEPENDENCIES.

## Finding 2: stage-mismatched score-field debris, 5th confirmed instance on this board

3115 arrived with `value=8, effort=5, intent_confidence=80` already set on a still-`backlog`
task, plus `implementation_confidence=3, review_confidence=2` — fields that only get set at the
`todo`/`review` stages, which this task had never reached (single comment, no PR referenced).
Same abandoned-refinement-pass signature as
[[sinema-3178-stale-score-fields-plus-3151-tracker-drift-confirmed]] and the 3111 case it
references — this board has now shown the pattern 5 times. No new handling needed: overwrote
`intent_confidence` (this stage's own field) with an honest re-score, left
`implementation_confidence`/`review_confidence` untouched since they're not owned by
refinement. Not worth a fresh knowledge doc per occurrence going forward — the existing notes
already cover the handling; only logging this instance because Finding 1 was worth writing up
anyway.

## Connections

- [[sinema-design-doc-split-into-sibling-tasks-check-titles-before-scoping-3155]]
- [[sinema-3178-stale-score-fields-plus-3151-tracker-drift-confirmed]]
- [[sinema-3111-tool-surface-verify-already-exists-claims-plus-duplicated-scores]]
