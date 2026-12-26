---
title: TaskManager 6031 - quotation-backlog dispatch under the TODO template, auto-fire-retry correlation id 404s, Quote action reads "off" but the agent quote-prep move still works
source: JengoWork task 6031 (board 3, TaskManager), TODO-labelled dispatch with transition "quotation approval -> quotation backlog" by "Automatic fire retry (task 5524)", 2026-10-22
type: discovery
date_integrated: 2026-10-22
tags: [taskmanager, jengowork, quotation, quoted-cost, dispatch-label, correlation-id, handler-outcome, board-setting-5539]
relevance_to_jengo: any dispatch at `quotation backlog` for a task whose PR is already open; any handler-outcome call that answers 404
---

# 6031 - price the remaining work, do not rebuild a task that already has an open PR

## Dispatch
TODO-labelled prompt, live status `quotation backlog`. The prompt "Description" was the lane text ("set QuotedCost and move to quotation approval"),
same trap as [[taskmanager-5670-quotation-backlog-dispatch-on-already-shipped-task-requote-after-human-effort-edit-flag-planned-reimplementation-risk]].
PR #596 (slice A guide + PDF + API Keys hint) was already open, mergeable, not a draft: no worktree, no code edit, no AGENT_PROGRESS entry.
The activity log (`get_task_activity`) explained the loop: the owner moved quotation approval -> quotation backlog by hand on 20 Oct (to ask for the PDF),
the refinement lane re-dispatched twice, and the quote lane fired once more on 22 Oct 18:32.

## What worked
1. `update_task {quoted_cost: 40}` ONLY (effort 2 untouched, so no stale-quote event): response showed quote v1 `valid`. Rate = effort x EUR 20 (every valid quote on board 3).
2. `report_handler_outcome` with the prompt's `auto-6031-39b6b4d3` answered **404 "no handler run on this task has that correlation id"**. The same 404 as the
   `dispatch-...` ids; the working id from earlier refinement passes was the `sh-...` agent id of the newest `dispatched` event, but this quote dispatch left NO
   `dispatched` event (only an `assigned` at 18:32:57), so there was no valid id to try. Do not reuse an older lane's sh- id for a different lane's outcome.
3. Fallback that landed: `comment_on_task` first (line one `**What I need from you:** ...`, detail in a collapsed block), then `update_task {status: "quotation approval"}`
   -> 200, no err/gate, no score gate (implementation_confidence stays null; this pass builds nothing). Fresh GET confirmed status, quoted_cost 40.0, quote_status valid, comment present.

## Non-obvious
- `get_available_actions` lists `quote` as **unavailable: "quotation step is switched off for this board (task 5539)"** while the task sits in quotation backlog and the agent
  move backlog -> approval still succeeds (lane default_transitions [approval, input, ready]). The board setting hides the action, it does not close the lane edge.
  Say so in the comment and offer the human the direct `plan` action as the alternative, instead of silently choosing.
- For a task with an open PR, approving the quote into planned dispatches an agent for the LAST step (merge + the small doc fix a prior pass flagged), not a build. The ask
  line must say that, otherwise the approver reads EUR 40 as a new implementation.
- Duration has no field; it goes in the comment (about 1 hour agent time + review wait).
