---
title: TaskManager 5408 Board Views epic - a team member's "Needs human attention" picture beats the earlier 5-column text (4 columns, a strip, cross-board); spec-only work parked by the confidence hold at 70
source: JengoWork task 5408 (TaskManager board 3), children 5411 / 5412 / 5416 / 5421, 2026-10-13
type: pattern
date_integrated: 2026-10-13
tags: [taskmanager, board-views, epic, design-picture, human-view, spec-sync, refinement-stale, attachments-upload, advance-hold]
relevance_to_jengo: whoever builds or reviews 5412 / 5416 / 5421 / 5411 needs the decisions taken here; any "update the tasks from this picture" request on an epic follows the same recipe.
---

# The request

the owner's only comment on epic 5408: "added another picture, maybe you can based upon it update the tasks with his new view so it can be also used in the implementation". The attachment (id 1988) is byte-identical (same sha256) to the one already on 5416 ("franks design picture for the board view, the human understandable view", id 1989). So the "new" picture was not new; the children simply had never been rewritten from it. The epic has `children: []` - the epic/child link is prose only (`Epic: #5408` in each description), so children had to be found by reading the description's child list.

# What the picture says versus the old task text

| Old text (5412 / 5416 / 5421) | Picture |
|---|---|
| 5 columns: Draft, Needs your input, Needs your approval, Release gate, Just completed | 4 columns: INPUT NEEDED, NEEDS APPROVAL, ACCEPTANCE, RELEASE. Header literally says "4 columns". No Draft, no Just completed |
| 6th collapsible "Jengo working" column | full-width collapsed strip "JENGO IS WORKING ON THESE" under the columns, with an "Expand full workflow" link |
| per-board | "46 tasks across 7 boards" - cross-board, plus "switch to full view" |
| nothing | stage chips with counts (PRIORITIZE 8, REFINE 12, QUOTE 4, EXECUTE 0, ACCEPT 20, RELEASE 2, OBSOLETE 3); inline card actions (Answer/Snooze, Approve/Change, Approve quote/Re-quote, Approve/Reject, Accept/Changes, Ship to prod/Hold); release bundle cards; card checkboxes; floating "Zoom on a task" |

Arithmetic worth knowing: the header's 46 = the chip counts with OBSOLETE (3, dimmed) left out (8+12+4+0+20+2). The column badges sum to 40 (12+6+20+2), so the mock's numbers do not reconcile; the spec says to derive counts from data. "(default max per #36)" in the header is undecodable (#36 is the done cross-board list with review batches); the spec records a default (cards per column, #36's page size) and lists it as an open point.

# Recipe used (reuse it)

1. Download the picture with `GET /api/attachments/{id}` (not the item-prefixed variants) and compare sha256 across tasks before assuming it is new.
2. Upload it to every child that will be implemented: `POST /api/items/{id}/attachments` as multipart `-F "file=@x.png;type=image/png"` works for the agent key (200, returns the sha256). Use a descriptive filename; same-filename uploads on one task collapse into versions.
3. Rewrite descriptions in plain ASCII only (the server mojibakes dashes/arrows/euro signs on PUT - the epic's own old description was already corrupted that way). Build the JSON with `ensure_ascii=True` and a script that asserts ASCII.
4. A description PUT changes `refined_spec_hash` -> `refinement_status` flips to `stale` on every edited task (SpecHash). Status, value and effort stay untouched; stale only triggers re-refinement when the task re-enters the refinement lane (RefinementReuse). 5412's effort 5 is probably too low now: release bundles and Snooze have no backend on develop.
5. Put the full spec in the task that will be built (5412), a summary + reconciliation table in the epic, and a pointer comment on each child.

# Decisions taken (picture wins, all reversible, all stated in the tasks)

4 columns; Draft and Just completed live in the full view; the Jengo part is a strip; one view at two scopes (home = all boards, board = one board); "Expand full workflow" assumed to open the Phases view (5411); input and approval stay separate columns; priority score shown on cards as in the picture although 5420 says "no scores by default" (open point).

# Status mechanics seen again

Spec-only work, no PR, interpretation-heavy -> honest implementation_confidence 70 -> `[CONFIDENCE] ... parked for human approval` (advance hold, stage execute) - see [[taskmanager-advance-hold-5265-403s-agent-forward-move-review-loops-until-human-clears-watchdog-4454]]. `todo -> review` is not an allowed transition on board 3 (403 `not in the allowed transitions configured for this lane`); the working order is `todo -> busy`, then review. A 429 on a status PUT returns an empty body, so a JSON parse of the response file fails with "Expecting value" - re-read the task before assuming the PUT failed. The score was not raised to pass the gate.
