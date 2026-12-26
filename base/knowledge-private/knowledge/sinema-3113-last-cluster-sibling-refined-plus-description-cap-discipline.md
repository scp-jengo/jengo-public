---
name: sinema-3113-last-cluster-sibling-refined-plus-description-cap-discipline
description: Refined Sinema task 3113 (build script as artifact, no-model re-run) — it was the last unrefined sibling in the docs/agent-sessions.md cluster; scope was settled by two already-refined siblings naming 3113 by number, not fresh investigation. Also: a design-doc-derived spec's first draft ran 80% over the 2485-char cap.
metadata:
  type: project
---

Task 3113 ("Build script as the deliverable: register it and re-run with parameter overrides")
was the LAST still-`backlog` ticket in JengoWork board 27's `docs/agent-sessions.md` cluster
(see [[sinema-design-doc-split-into-sibling-tasks-check-titles-before-scoping-3155]] and
[[sinema-agent-production-session-cluster-plus-jengo-agi-reuse-3116]]). Every other sibling in
the 3109-3184 range is now `refined`, `needs input`, or `someday` — as of 2026-09-14 the whole
cluster is spec-complete except for 3184's own open decision.

## Scope came from siblings, not fresh reading

Same move as [[sinema-3115-narration-building-block-reverse-predecessor-lookup]]'s Finding 1,
confirmed a second time: two ALREADY-REFINED siblings named 3113 explicitly.
- 3114 (document-to-deck recipe) Technical notes: "Deviations surface via 3113's account, not
  built here" — settles that the "written account of what the session did and why" deliverable
  belongs to 3113, not 3114.
- 3184 (recipe-storage decision, `needs input`) Done-when: "Tasks 3114 ... and 3113 (its
  build-script deliverable) need this settled first" — names 3113 as a dependent, which is why
  3184 was added to 3113's own HARD PREDECESSORS despite 3113's actual artifact-registration
  scope not obviously needing a recipe-storage answer on its own reading of the design doc.
- HARD PREDECESSORS landed: 3109 (session runtime), 3111 (`publish` tool, reused for the
  video/side-artifact half of registration) — both `refined`, zero code yet.

Grepping every sibling's description for the ticket's own number (not just title-keyword
overlap, the 3155 note's technique) is a cheap, reliable way to inherit both SCOPE and
PREDECESSOR decisions another refinement pass already made.

## The description hard-cap is a real constraint on design-doc-derived specs

The refinement procedure's own char budget (target 600-1500, hard cap 2485) is easy to blow
past when the source is a long, detailed design doc (`docs/agent-sessions.md` here) — the first
full draft came in at 4522 characters, 82% over cap, and needed 7 rounds of trimming (mostly
cutting connective prose in Technical notes and folding "How to review" into "How to test") to
land at 2483. Cause: pulling forward too much of the design doc's own explanatory language
instead of stating only what the Done-when checkboxes need. For any future design-doc-split
sibling ticket: draft Done-when/How-to-test/Technical-notes as terse bullet fragments from the
start (verb-first, no restated rationale already covered in Problem/Solution), and check
`len(description)` after the first draft rather than after "final polish" — cutting 45% out of
a finished-feeling draft costs more turns than writing tight the first time.

## Connections

- [[sinema-design-doc-split-into-sibling-tasks-check-titles-before-scoping-3155]]
- [[sinema-agent-production-session-cluster-plus-jengo-agi-reuse-3116]]
- [[sinema-3115-narration-building-block-reverse-predecessor-lookup]]
