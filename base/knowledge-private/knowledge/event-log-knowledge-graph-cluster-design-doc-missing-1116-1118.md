---
title: Event-log/knowledge-graph task cluster (1116-1119) all cite a DESIGN.md that does not exist
source: JengoWork task 1118 refinement session, 2026-09-01
type: discovery
date_integrated: 2026-09-01
tags: [clickup-refinement, jengowork, event-log, knowledge-graph, missing-design-doc, jengo-agi]
relevance_to_jengo: saves a repeat search across every sibling task in this cluster
---

# Event-log/knowledge-graph cluster's DESIGN.md citation is dead across all sibling tasks

## Core Claims

1. JengoWork board 1 tasks 1116, 1117, 1118, 1119 (and likely any further `[event-log]`-tagged siblings) all cite the same design doc: `jengo-knowledge-private/proposals/2026-08-event-log-knowledge-graph/DESIGN.md`.
2. That file, and the whole `proposals/2026-08-event-log-knowledge-graph/` directory, does not exist anywhere in `jengo-knowledge-private` (confirmed via `find`/`Get-ChildItem` on 2026-09-01 for task 1118).
3. Task 1116 (the first task in the cluster, already refined) independently discovered and recorded the same gap in its own Technical notes: *"The ticket's own 'Design:' citation ... doesn't exist - don't rely on it."*
4. This matches the established pattern from `refinement-missing-design-reference-attachment-is-a-predecessor-not-needs-input-869eqp21q.md`: a missing referenced artifact is a nameable prerequisite/gap to ground the spec around, not an ambiguous decision requiring `needs input`.

## Key Concepts

- The event-log cluster's real, ground-truth schema is 1116's own Done-when/Technical notes (`events/SCHEMA.md`, `events/<role>.jsonl`, one file per role), not the missing DESIGN.md.
- `jengo-knowledge-private/memory/*.md` already has a live `[[name]]`-link convention (see MEMORY.md and its per-topic memory files) that the knowledge-graph projection job (1118) can build on instead of inventing new link syntax.

## Implications for Jengo

Any future refinement or implementation session touching task 1117 (still `backlog` as of 2026-09-01, "Gated self-modification: expected-effect on every rule/skill change + rejected-experiments registry") or further event-log/knowledge-graph siblings should NOT spend a search cycle looking for `proposals/2026-08-event-log-knowledge-graph/DESIGN.md` — it was never created. Ground any spec in the real, already-refined artifacts instead: 1116's schema definition, and the existing `[[links]]` convention in `jengo-knowledge-private/memory/`.

## Connections to Existing Knowledge

- [[refinement-missing-design-reference-attachment-is-a-predecessor-not-needs-input-869eqp21q]] — same underlying pattern (missing referenced artifact = nameable predecessor, not a needs-input blocker), this is a second, cluster-wide instance of it rather than a one-off attachment.

## Actionable Takeaways

- Task 1118 was refined around task 1116's real schema, with 1116 named as a HARD PREDECESSOR (it is `refined` but not yet implemented — `events/*.jsonl` doesn't exist yet either).
- If task 1117 reaches refinement next, check this doc first instead of re-discovering the missing DESIGN.md from scratch.

## Update — 2026-09-01, task 1116 implemented

Task 1116 shipped (PR #134, `<github-org>/jengo-agi`): `events/SCHEMA.md` now exists, plus 3
wired role emitters (`session`, `clickhub-coder`, `reviewer`) in `AgentCoordinator.cs`.
`events/*.jsonl` now exists for those 3 roles (with one sample line each). 1118's HARD
PREDECESSOR is unblocked. See [[event-log-system-live-schema-plus-3-wired-emitters-1116]]
for the full implementation record.
