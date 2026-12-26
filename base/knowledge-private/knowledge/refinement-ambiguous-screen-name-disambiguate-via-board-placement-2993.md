---
title: Ambiguous UI-screen name in a backlog ticket — disambiguate via board placement, not just wording
source: JengoWork task 2993, 2026-09-13
type: pattern
date_integrated: 2026-09-13
tags: [refinement, jengowork, jengo-agi, taskmanager, disambiguation]
relevance_to_jengo: Jengo now maintains two adjacent products that legitimately share UI vocabulary ("Projects" screen exists in both) — this is the first time that ambiguity actually mattered for correctly scoping a fix, and it will recur.
---

# Ambiguous UI-screen name — disambiguate via board placement

## Core Claims
1. JengoWork's own board list has 59 boards, and at least two of Jengo's own products each render a screen a user would naturally call "the projects screen": TaskManager's Sidebar (`frontend/src/Sidebar.tsx`, header literally "Projects", lists folders/boards) and the Jengo AGI admin dashboard's Projects tab (`wwwroot/index.html`, `activeTab==='projects'`, lists `ProjectConfiguration` entries).
2. A vague backlog ticket citing only "the projects screen" with no file/screenshot can plausibly mean either. Text-only clues (a prior AI-drafted comment's wording, "navigate", "collapsed") don't reliably disambiguate — both screens fit that vocabulary.
3. The task's OWN BOARD PLACEMENT is a stronger signal than prose wording: JengoWork has a dedicated "TaskManager" board (id 3) for bugs about the tool itself, separate from the "Jengo AGI" board (id 1) for the admin dashboard's own bugs. A ticket about TaskManager's own UI would normally be filed on board 3, not board 1 — so a ticket sitting on board 1 is weak-but-real evidence it's about the Jengo AGI product, not the TaskManager tool.
4. Code-shape evidence corroborated the board-placement read: TaskManager's Sidebar already has an existing, working collapse mechanism for folders (`expanded` Set, starts empty = collapsed by default) — the literal complaint "need to be collapsed by default" doesn't describe a gap in that screen. The Jengo AGI Projects tab has ZERO collapse mechanism for its per-project cards (`filteredProjects.map` renders every field/action unconditionally) — an exact, unambiguous match for "need to be collapsed by default."

## Key Concepts
- **Board placement as disambiguation signal**: when a JengoWork board taxonomy has a dedicated board per product/repo, the board a ticket landed on is evidence about which product's codebase the reporter meant — not decisive alone, but combinable with other evidence.
- **Structural fit over prose fit**: when two candidate code locations both superficially match a vague description's words, check which one has a literal, mechanism-level gap matching the complaint (here: total absence of any collapse toggle) vs. one that already partially/fully implements the described behavior.

## Key Relations
- Vague ticket wording + multiple candidate screens sharing that wording → board placement + code-shape evidence jointly resolve it more reliably than either alone.
- A screen that already has a partial fix for the described complaint (TaskManager folders already collapse) is weaker evidence of being the ticket's true target than a screen with a total, literal gap (Jengo AGI Projects cards never collapse).

## Implications for Jengo
When refining a UI-complaint ticket that names only a generic screen label ("the X screen", "the Y page") shared by more than one Jengo-operated product: before drafting a spec, (1) check whether the tracker has a dedicated board for the ambiguous product and note which board this ticket actually sits on, (2) grep BOTH candidate codebases for the literal complaint (e.g. "collapse", "expand", "toggle") to see which one has an actual mechanism-level gap vs. one that already substantially does what's being asked for. Write the resolution reasoning into the refinement comment (not just the chosen answer) so a human catches a wrong call cheaply, and keep `intent_confidence` moderate (60-70%) rather than high when the disambiguation rests on inference rather than a citation in the ticket itself.

## Connections to Existing Knowledge
- Related to the general "verify a memory/claim against live state before trusting it" principle, but this is a same-session disambiguation, not a stale-memory case.
- Sibling to the DECISION PROPOSAL guidance in the refinement skill (needs-input for genuine either/or) — this case did NOT need needs-input because the investigation itself produced a confident-enough answer (board placement + total code-level gap in one candidate, none in the other), illustrating where the line sits between "propose and move to needs input" and "just proceed with a proposal name-checked in the spec."

## Actionable Takeaways
- Before writing a Definition of Ready for a screen-name-ambiguous ticket, run the board-placement check described above as a first step, not an afterthought.
- Name the alternate interpretation explicitly in the refinement comment/description's Technical notes so the implementer can self-correct in one glance if the call was wrong, without needing another refinement round.
