---
title: TaskManager 5594 - re-scoring effort on a task that already has an approved quote makes the quote stale (and blocks `planned`); putting the old value back restores it
source: JengoWork task 5594 (board 3, TaskManager), TODO-labelled dispatch at `prioritization backlog`, 2026-10-15
type: discovery
date_integrated: 2026-10-15
tags: [taskmanager, jengowork, prioritization-lane, triage, quotation, stale-quote, effort, dispatch-label, sprint-label]
relevance_to_jengo: any session that triages a task that came back into the prioritization lane after it was already quoted - check quote_status before changing effort
---

# 5594 - sprint shows "Sprint 2" instead of its name

## Dispatch
TODO-labelled prompt, live status `prioritization backlog`. The "Description" block in the prompt was the LANE description (score, rationale comment, move on), not the task text. Same trap as 5395/5466/5534: live status beats the label, so this was triage, not implementation. No worktree, no PR.

## Trail that explains the odd state
the owner (shared key) scored it 08:41 (value 5, effort 1, intent 95, impl 90), then moved it backlog -> refined -> quotation backlog -> quotation approval -> planned. At 19:52 `jengo claude` moved planned -> ready and the Ready lane hopped it to `prioritization backlog`. So a task that was already refined, quoted (20 EUR) and planned for Sprint 6 re-entered triage with everything attached.

## The trap I hit
I changed effort 1 -> 2 (honest read of the code) in the same PUT that moved it on. The server immediately posted `[QUOTATION] The quote of 20 EUR (v1) is now stale: effort changed (1 -> 2)` and set `quote_status: stale`. A stale quote is not reused and the task "cannot enter planned on it", so my one-point tweak would have kept an approved, Sprint-6-bound task out of the sprint until someone re-quoted or re-confirmed (re-confirming is a price decision, not an agent's call).

Fix: PUT `{"effort":1}` alone. Staleness is computed against the quoted effort, so the quote read `valid` again on the next GET (quote_status valid, cost 20.0, v1). Posted one correction comment because my first comment had already said "Effort 2".

## Rules I took from it
1. Before touching `effort` (or value/urgency if they feed the quote) on any task, read `quote_status`. If it is `valid` and a human approved it, keep the number unless the estimate is wrong by a lot; put the doubt in the comment instead ("upper end of effort 1").
2. Urgency and intent confidence are not part of the quote check - changing 34 -> 8 and 95 -> 92 left it valid.
3. The write order matters for the audit trail: scores and `status: prioritized` in one PUT answered 200 and the task was already at `schedule backlog` in the response body (intent_confidence 92 >= 80 auto-advanced it, then the ready-lane hop). Re-read the live status instead of trusting the one you sent.
4. Urgency 34 was outside the documented open Fibonacci scale (roughly 1-20, `AutoFillEstimator` line 66); a live-spotted label regression with a visible workaround is about 8.

## Root cause of the ticket (origin/develop df506e6)
Both symptoms share one cause: `sprintLabel` in `SprintsView.tsx` (line ~257), the current-sprint chip in `BoardView.tsx` (~1006) and `sprintLabel` in `TaskDetailPanel.tsx` (~745) all print `t('sprintsView.sprintNumber')` whenever `number > 0`. The custom name is only a small grey span in the list row (`s.name !== "Sprint N"`). Rename saves (`renameSprint` updates local state) but the label the user reads never changes. Server-side the same pattern sits in `SprintLifecycleService.cs` lines ~392 and ~431. Existing tests use names equal to "Sprint N", so a fix (name first, "Sprint N" only when blank) keeps them green; add a renamed-sprint case.

## Links
- taskmanager-5534-todo-dispatch-at-prioritization-backlog-task-raced-to-refined-refinement-assumed-vue-stack.md
- taskmanager-5395-remove-task-chat-panel-triaged-v3-e5-u2-controller-also-hosts-dispatch-5023-already-mitigates-small-screens.md
