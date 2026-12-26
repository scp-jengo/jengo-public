---
title: A code comment can already name the exact feature gap a later backlog ticket describes, ahead of time
source: JengoWork task 462 (taskmanager, "quick status change buttons" in the fullscreen task editor), 2026-08-17
type: pattern
date_integrated: 2026-08-17
tags: [taskmanager, frontend, refinement-technique, investigative-technique, code-comment-as-spec]
relevance_to_jengo: a fast, high-confidence way to turn a vague backlog one-liner into a fully-scoped spec — grep the codebase for the ticket's own vocabulary in comments before designing a solution from scratch.
---

# A code comment can already name the exact feature gap a later backlog ticket describes

## Core Claim

When refining a vague one-line backlog ticket on a codebase Jengo has touched before, grep
for the ticket's own distinctive nouns across recent related files *before* designing a
solution. Sometimes the implementer of a related, earlier feature already wrote a comment
that explicitly contrasts what they built with a still-missing sibling behavior — and that
comment names the exact gap the new ticket is describing, months before the ticket existed.
Finding it converts refinement from "design a solution" into "read the existing spec back
out of a comment and cite it."

## Confirmed occurrence

JengoWork task 462's raw backlog text: "when im opening a swimlane/status as a list of items
to edit them i want to be able to use the quick status change buttons as well." Vague,
lowercase, no punctuation — looked like it would need real design work to scope.

`frontend/src/TaskEditor.tsx` (the taskmanager repo's fullscreen task editor, built for task
48 — see `taskmanager-fullscreen-edit-48-refined`) opens exactly matches "opening a
swimlane/status as a list of items to edit them": clicking a card opens the lane's full item
list on the left with an editable detail pane on the right. Its own doc comment on the
`lanes` prop reads:

> "Every swimlane on the task's board, for the status dropdown — not the curated
> `defaultTransitions` subset Batch Review's one-click buttons use."

That single comment (written when task 48 shipped, with no connection to task 462) already
named: (1) what TaskEditor has (a full dropdown), (2) what it's missing (the curated
one-click buttons), and (3) exactly where the missing behavior already exists and works
(`BatchReview.tsx`, `lane.defaultTransitions`, configured in `LaneSettings.tsx`). The spec
for task 462 was already sitting in the code — refinement was verifying it, not inventing it.

## Why this works

- Comments written to explain a *deliberate exclusion* ("not X — X does Y elsewhere") are a
  stronger signal than comments describing what code does — the author was consciously aware
  of a sibling behavior and chose not to build it yet. That's a pre-existing scope boundary,
  not a guess.
- It also hands the refiner a working, reusable implementation to point at in Technical
  notes (`BatchReview.tsx`'s `.btn.transition` "Move to:" row, `lane.defaultTransitions`,
  `changeLane()` already defined in the same file) — turning what could have been an
  open design question ("should this reuse the dropdown or replace it? call a new API or
  reuse the move endpoint?") into "wire in Y, which already exists and already does Z."

## Implications for Jengo

- Before drafting a spec for a vague ticket on a familiar codebase, grep recent related
  files for the ticket's key nouns (here: "status", "transition", "quick") — including
  inside comments, not just identifiers. A `not X — X does Y elsewhere` style comment is a
  parenthetical TODO left by a previous session's own implementer.
  A comment claiming reuse is a claim to verify with a grep (see the sibling pattern
  `[[stale-comment-claiming-shared-content-locates-missing-wiring]]`, where the claim
  turned out to be FALSE); this is the mirror case — a comment naming a real, existing,
  working sibling mechanism, verified true by reading that sibling file directly.
- When it checks out, cite the exact file/line/function in Technical notes so the
  implementer doesn't have to re-derive it, and prefer reusing the already-wired handler
  (`changeLane()`) over calling a different endpoint (`api.transition`) the sibling feature
  happens to use for its own unrelated bookkeeping (batch handled-tracking).

## Connections to Existing Knowledge

- [[stale-comment-claiming-shared-content-locates-missing-wiring]] — same investigative
  habit (grep code comments before assuming new work is needed), opposite finding: that
  pattern catches a FALSE reuse claim; this one confirms a TRUE one.
- [[taskmanager-fullscreen-edit-48-refined]] — the predecessor ticket whose implementation
  comment is the artifact this pattern relies on.
- [[taskmanager-swimlane-dropdown-358-shipped]] — same repo, same `changeLane()`-style
  sibling-select-or-close navigation convention reused here.

## Actionable Takeaways

- On `taskmanager` (and any codebase with a similar comment-density convention), grep
  `frontend/src/*.tsx` for the ticket's key vocabulary, including inside `/** ... */` doc
  comments, before assuming a vague one-liner needs from-scratch design.
- A comment of the shape "not X — X does Y elsewhere" is worth treating as a pointer to an
  already-built, already-verified sibling implementation to reuse, not just background color.
