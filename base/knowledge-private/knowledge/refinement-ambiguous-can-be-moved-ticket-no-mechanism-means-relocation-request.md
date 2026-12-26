---
title: "Can be moved" ticket phrasing with no drag/sticky/fixed mechanism in the codebase means relocation request, not a bug
source: Task 869eg5mhy refinement (a client Insights, Changes page stats header)
type: pattern
date_integrated: 2026-08-10
tags: [clickup-refinement, ambiguous-ticket-phrasing, ui-reorder, disambiguation]
relevance_to_jengo: Recurring class of casually-worded bug report that looks like a bug ("X can be moved to Y") but is often a UX request in disguise ("X could/should be moved to Y") — refining it as either a phantom drag-bug fix or a vague investigation ticket both waste a cycle.
---

# "Can be moved" ticket phrasing — verify the mechanism before choosing bug vs. request

## Core Claims
1. A ticket phrased "[UI element] can be moved to [location]" is genuinely ambiguous in English: it can mean "a user is able to drag/relocate it there (broken interactivity)" or "it could/should be relocated there (a layout suggestion)" — especially likely with the owner's Dutch-to-English phrasing ("kan verplaatst worden" carries both senses).
2. The disambiguator is mechanical, not interpretive: grep the actual rendering code for the named element for anything that could make it literally move — `draggable`, a DnD library (react-beautiful-dnd, dnd-kit, Sortable), `position: sticky`/`fixed`/`absolute`, CSS `resize`, or a `transform` on an ancestor that would break a fixed containing block.
3. If none of those exist and the element renders in plain, static document flow (as here — a Tailwind CSS grid with `.stat-box` classes, zero position/drag properties), there is no live "moves" bug possible — it can only be a request to relocate it in the source layout.
4. Confirm the reported values (exact numbers/labels in the ticket) match the exact JSX block in question before concluding — that's what proves you found the right element, not just a plausible one.

## Key Relations
- Ambiguous imperative-sounding bug phrasing → grep for the literal capability it claims → mechanism found = real interactivity bug; mechanism absent = re-read as a request.
- This is a sibling of the "false-premise" and "architectural-reframe" refinement checks already documented (`refinement-migration-ticket-references-code-that-was-never-built.md`, `refinement-architectural-reframe-when-spec-mismatches-codebase.md`) — same shape (verify the claimed mechanism exists before drafting a spec around it), applied to interaction/positioning claims instead of data/architecture claims.

## Implications for Jengo
When a ticket describes a UI element as capable of some spatial/interactive behavior, do not draft a "fix the drag bug" spec on the strength of the wording alone. Run the mechanism check first; if it comes back empty, reframe the ticket as a plain reorder/relocation request with a concrete before/after description, and spec the Done-when around final position + no behavior change (data-fetching, translation keys, state untouched) rather than "fix the broken drag."

## Connections to Existing Knowledge
- [[refinement-architectural-reframe-when-spec-mismatches-codebase]]
- [[refinement-migration-ticket-references-code-that-was-never-built]]

## Actionable Takeaways
Add this mechanism-check step to the refinement Phase 2 checklist for any ticket whose title/body uses movement/drag/resize language about a specific UI element: grep for `draggable`, DnD libraries, and CSS position/resize/transform on that element and its ancestors before deciding whether the ticket is a bug fix or a layout-reorder request.
