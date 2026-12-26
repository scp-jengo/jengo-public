---
title: TaskManager 5554 - the owner answered "A" but withdrew the premise; the wish was already live (5534 slide-over), so the spec shrank to two verified gaps
source: JengoWork task 5554 (board 3, TaskManager), BACKLOG refinement after needs input -> backlog, 2026-10-15
type: discovery
date_integrated: 2026-10-15
tags: [taskmanager, jengowork, refinement, human-attention, slide-over, intervene, decision-proposal, rescope, already-shipped, live-verification]
relevance_to_jengo: a decision-proposal reply that says "misunderstanding" is a re-scope signal, not an answer to build; check the sibling tasks that already shipped the wish before drafting anything
---

# 5554 - "see the task when I click it, then return" was already shipped by 5534

## What happened
- 5554 asked for the stuck page (opened by Intervene, task 5535) and the task context side by side. A Decision proposal (A popup + panel, B extension, C remote browser) went out at 20:18Z on 2026-10-14 and the task sat in `needs input`.
- the owner replied 2026-10-15 15:09Z: "A. I think there was a misunderstanding here. I just want to see the jengo work task in the needs human attention screen when i click on it, and then be able to return to the needs human attention screen, and frankly i think most of it is already in place" and moved it back to `backlog`.
- The letter "A" was NOT an instruction to build the popup. The rest of the sentence withdrew the whole side-by-side premise.

## What was already in place (verified, not assumed)
- 5534 (PR #356, commit 949b00c, task status `done`) = `TaskSlideOver`: every card click in `HumanAttentionView` (title, Answer/Decide/Open, Jengo strip task) opens the task detail in a right-hand panel; x / Escape / backdrop closes it onto the SAME queue (filters, scroll, selection kept).
- 5535 (PR #355, commit 632542b, `done`) = blocked_url / blocked_element_selector / blocked_reason + the Intervene link on the card. The description's hard predecessor ("5535 not merged") had gone stale within ~1.5 h of the proposal (merged 21:43Z).
- Live proof: `GET /api/version` sha 4412a40 has both commits as ancestors (`git merge-base --is-ancestor`), and the shipped bundle (`/assets/index-*.js`) contains `task-slideover`, `slideover-panel`, `hv-intervene`, "Open full page".

## The two gaps that were real (read from origin/develop)
1. The panel reads `/api/tasks/{id}` (`TaskDetailDto`), which has NO blocked fields, so the panel shows neither "Jengo is stuck on SITE: reason" nor the Intervene link; only the card behind the backdrop does. The work-item and v2 payloads do carry them.
2. "Open full page" calls `openTaskByPublicId` -> `/board/{ref}/task/{id}`; closing that editor lands on `/board/{ref}/full` (lane board, BoardView ~L371), not on the attention screen. Only browser Back returns (popstate restore exists), no in-app back link.

## Outcome
Rewrote 5554 as that polish only (title: show blocked reason + Intervene link in the task panel). Scores value 8->3, effort 8->5, urgency 3->2, intent_confidence 60->50. PUT `prioritized` auto-hopped to `schedule backlog` (normal pipeline hop). One comment closes the old scope and tells the owner he can mark it obsolete if the existing panel is enough.

## Pattern to reuse
1. A reply that opens with a letter but continues with "misunderstanding" / "already in place" is a re-scope. Do not build the chosen option; do not re-ask a bare question either.
2. Look for the sibling task that already shipped the wish (grep the repo for the same meeting's tasks, `git log --grep`, task status `done`), then prove it live: version sha ancestry + a grep of the served bundle for the feature's data-testid / label strings (no login needed).
3. Name only gaps found by reading the code (which payload lacks the field, where close navigates). Score them honestly low, keep intent_confidence near 50 when you are unsure the human wants the extras, and let the intent hold route it past the owner instead of bouncing a second question.
4. Re-check every named predecessor on dispatch; a proposal's "blocked on X" claim can be hours stale.

Related: [[predecessor-merged-but-scope-already-shipped-by-unlinked-followup-869er68p5]], [[clickup-intentional-rescope-via-comment-vs-accidental-requeue-869ekj972]], [[taskmanager-5534-todo-dispatch-at-prioritization-backlog-task-raced-to-refined-refinement-assumed-vue-stack]], [[taskmanager-5535-fabricated-pipeline-trail-task-in-acceptance-agents-cannot-move-back-built-from-scratch]].
