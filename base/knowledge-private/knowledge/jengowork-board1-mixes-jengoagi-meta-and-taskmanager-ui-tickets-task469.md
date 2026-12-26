---
title: JengoWork board 1 ("Jengo AGI") mixes jengo-agi orchestrator meta-tickets with raw TaskManager UI feature requests that belong to the same repo as board 3
source: JengoWork task 469 refinement (board 1)
type: discovery
date_integrated: 2026-08-18
tags: [taskmanager, jengowork, jengo-agi, board-mapping, refinement, clickup-refinement-skill]
relevance_to_jengo: Closes a repo-mapping gap in clickup-refinement.md's Phase 1 table, which only documents JengoWork boards 3/6/7/8, not board 1.
---

# Board 1 is not a separate product from board 3 - it is a mixed inbox

## Core Claim

JengoWork board 1 ("Jengo AGI", `list.id == "1"`, `<internal-url>`)
looks at first glance like it should map to the `jengo-agi` C# orchestrator repo, by name alone -
and some of its tickets genuinely are jengo-agi-side (task 468, "Have jengo-agi set Effort and
Value when refining JengoWork tasks"; task 3, "Point jengo-agi at the TaskManager v2 API"; task 4,
"Add RepoWatch..."). But board 1 also holds plain TaskManager **frontend UI** feature requests
with zero jengo-agi content at all - task 469 ("add a task while modifying tasks in a
status/swimlane list") and its sibling task 470 (human/AI handling checkbox) are both
`frontend/src/*.tsx` UI asks, phrased almost identically to confirmed board-3 tickets (462, 463).
Likely origin: board 1 is where the owner's voice-captured quick-add lands by default, regardless
of which product the idea is actually about - not a deliberately product-scoped board the way 3/6/
7/8 are.

**Practical rule:** don't infer the target repo from the board name/number alone on board 1. Read
the ticket content: if it describes UI behavior in a board/swimlane/task-editor context, it is a
`<github-org>/taskmanager` (`C:\projects\taskmanager`) frontend ticket, identical repo to board 3 -
just resolve it the normal way (grep `frontend/src/*.tsx` for the described screen). If it
describes jengo-agi's own orchestration/dispatch/prompt behavior, it targets `jengo-agi`
(`<jengo-root>-agi`, see `AgentCoordinator.cs`). A single board 1 refinement pass can need
either resolution depending on the individual ticket - task 468 and task 469, filed minutes apart
on the same board, needed two different repos.

## Example (task 469)

Description: "when i am modifying tasks from one status/swimlane in a list i also want to be able
to add a new task." Root-caused directly in `taskmanager` (no jengo-agi involvement): the
fullscreen `TaskEditor.tsx` (opened by clicking a card - shows every task in that lane down the
left side, see `taskmanager-fullscreen-edit-48-refined.md`) has no add-task control at all. The
only quick-add UI lives in `Lane` inside `BoardView.tsx`, and it's unreachable while the editor is
open because `BoardView` swaps its entire lanes view out for `<TaskEditor>`
(`if (openItem && openLane) return <TaskEditor .../>`). Fix: add an `onAdd` prop to `TaskEditor`,
wired the same way `onMoveToLane` already is, calling the existing `api.createItem(board.id,
lane.id, title, description)` + reusing the existing `splitQuickAdd()` helper - no new backend
endpoint.

## Recurring pattern worth watching

This is the THIRD board-3/board-1 TaskManager ticket in a row (462 quick-status buttons, 463
shareable URL, now 469 add-task) where the gap is specifically "`TaskEditor.tsx`'s fullscreen view
is missing an affordance that `BoardView.tsx`'s normal Kanban view already has." Worth checking
`TaskEditor.tsx` against `BoardView.tsx`/`Lane` feature-parity directly (rather than re-deriving
from the ticket text alone) on any future ticket describing something as "missing" inside the
task editor / swimlane-list view - it also has drag-to-reorder-cards absent from `TaskEditor`'s
left-hand list, and the `Lane`-only `wipLimit` display, unverified against tickets so far but a
plausible next gap.

## Correction (2026-08-18, task 470 refinement) — the task 470 example above was wrong

This doc originally cited task 470 ("human/AI handling checkbox") as a pure `taskmanager` UI ask,
classified from the TITLE alone by pattern-matching it against confirmed board-3 UI tickets
(462/463/469). That was premature: task 470's full body reads "...this is to prevent tasks that a
human needs to do to be picked up by AI..." — an explicit requirement on the **orchestrator's own
dispatch behavior**, not just a UI checkbox. Reading the whole description (not just a title that
resembles a prior sibling's shape) surfaced a second, jengo-agi-side Done-when item: the task-poll
loop that gathers backlog/todo candidates already skips human-owned *statuses* wholesale via
`ClickUpMonitor.cs`'s `HumanOwnedStatuses` set (`Services/ClickUpMonitor.cs`) — the natural mirror
is a per-task skip on the same field, filtering out "Human"-flagged tasks after the list-tasks
fetch, scoped to JengoWork-sourced tasks only (real ClickUp tasks have no such field and must fail
open). Task 470 was refined as a two-repo spec (`<github-org>/taskmanager` UI/API + `jengo-agi`
poll-loop filter), same shape as task 468, not the taskmanager-only shape this doc first claimed.

**Generalized lesson:** on board 1, a title that pattern-matches a confirmed board-3-style UI
ticket is NOT sufficient to conclude "taskmanager-only" — always read the full body for a clause
describing orchestrator/dispatch/agent-pickup behavior before ruling out `jengo-agi`. A ticket can
need BOTH repos even when its title reads exactly like a pure UI ask.

## Cross-reference

Skill table gap: `jengo-system-private/skills/clickup-refinement.md`'s Phase 1 list-to-repo table
(around the JengoWork board 3/6/7/8 rows) had no board 1 entry at all before this session - added
alongside this doc, corrected 2026-08-18 (task 470) to reflect the two-repo shape above. See also
`taskmanager-quick-status-buttons-462-refined.md`, `taskmanager-task-url-463-refined.md`, and
`jengowork-clickup-v2-value-effort-not-exposed-task468.md` (same-day sibling on the same board,
jengo-agi-side).
