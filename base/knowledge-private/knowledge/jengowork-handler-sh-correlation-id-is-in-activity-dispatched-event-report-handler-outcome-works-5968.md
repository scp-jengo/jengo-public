---
title: The handler run's sh- correlation id IS reachable (task activity "dispatched" event) and report_handler_outcome works with it
source: JengoWork task 5968 (refinement backlog handler, run 318, 2026-10-21); corrects knowledge/jengowork-handler-run-correlation-id-never-reaches-session-statehandler-envelope-mismatch-5958.md
type: discovery
date_integrated: 2026-10-21
tags: [jengowork, taskmanager, state-handler, handler-outcome, correlation-id, refinement, report_handler_outcome, activity-log]
relevance_to_jengo: every automatic-lane handler session (Refinement, Quotation, Schedule, Deploy) can finally file a real outcome and ask for one lane transition instead of leaving a comment and a run stuck in `dispatched`
---

# The sh- id is in the activity log - the tool works

## What the earlier docs said
The 5958 doc and ~12 follow-up sessions (4972, 5444, 5450, 6043, 6160, 6190, 6207, 6208 ...) all concluded: the prompt carries no usable correlation id, `GET /api/items/{id}/handler-runs` omits it, `POST .../handler-outcome` with `JENGO_RUN_ID` (`run-...`) or the prompt's `dispatch-<task>-<guid>` id answers 404, so the outcome has to go in a comment and the run stays `dispatched`.

## What is actually true (task 5968, 2026-10-21)
`get_task_activity` (newest first) contains, as its first event, a `dispatched` row:

`started Jengo on demand: agent sh-8243859807714d42aac849269e954ec2 via the 'refinement backlog' lane's own automation (task 5848)`

That `sh-<32 hex>` token is the `stateHandler.correlationId` the 5958 doc was looking for. Calling

`report_handler_outcome(task_id="5968", correlation_id="sh-8243...", outcome="needs_input", request_transition_to="refinement input", summary=..., evidence={...})`

returned `{"run_id":318,"run_status":"completed","outcome":"needs_input","transition_result":"moved","pending_approval":false}`. The run record closed, the task moved refinement backlog -> refinement input, the agent was unassigned, the summary became comment 31721 (author = the shared key, "the owner") with a `[Handler outcome - refinement backlog: needs_input]` footer, and a system comment `[HUMAN-INPUT] ... nobody is assigned` followed. `handler-runs` run 318 matches (`queuedUtc` = the dispatch time, `enteredByName` the owner).

The id only exists for a dispatch that was started through the lane automation. The `dispatched` event is written a few seconds after the session starts, so read activity once at the start; if there is no `sh-` token, fall back to the comment-only outcome of the 5958 doc. The `dispatch-5968-<guid>` prompt id was not tried this time (other sessions record it as 404).

## Quirks to avoid
- For `needs_input` the tool puts `**What I need from you:**` in front of `summary` itself. Do not start the summary with it: mine produced `**What I need from you:** **What I need from you:** ...` in comment 31721 (comments cannot be deleted on JengoWork). Start the summary with the plain one-line ask (max 120 chars), then `---` and the `<details>` block.
- The tool, not the agent, does the move; never also PUT the status. A description-only `update_task` before it left the card in `refinement backlog` (value 5 / effort 2 / urgency 5 / intent 82 were already set; no auto-advance), so the order description -> outcome is safe.
- `request_transition_to` takes the lane NAME as spelled on the board (`refinement input`); an unknown or disallowed lane comes back as the server's own refusal and the same id may be retried.

## Why 5968 landed in refinement input
The card asked for the merged-in version to be visible in the task detail view. PR #594 (tasks 6037/6011, commit 6ddf2d3e, merged 2026-10-20) had already moved the confidence-score row with the version chip out of the collapsed "Jengo details" section; live v822 (sha 9f266a06) contains it. The first refinement dispatch of 5968 had died on 2026-10-20 (run 93, HTTP 503 `no_capacity`, 3 attempts), which is how a stale premise outlived its fix. Recipe for a "not visible in the UI" ticket: `git log -S"<testid or i18n key>" origin/develop -- <file>`, then `git merge-base --is-ancestor <fix sha> <sha from /api/version>`, before drafting any solution; list the residual question (here: the chip sits low in the panel) as the human ask.

## Reuse
In any state-handler session: (1) `get_task_activity` -> newest `dispatched` event -> copy `sh-...`; (2) do the work with normal `update_task` description/field PUTs, no score writes; (3) `report_handler_outcome` once, then re-GET the task and comments to confirm status and the comment text. Related: [[jengowork-handler-run-correlation-id-never-reaches-session-statehandler-envelope-mismatch-5958]], task 5958 (prompt fix) is still worth finishing so the id is printed in the prompt, but it is no longer blocking.

## Addendum 2026-10-21 (task 6195, run 325): the activity `sh-` id goes stale after a retry

`report_handler_outcome` with the `sh-<guid>` id from the newest `dispatched` activity event answered `404 no handler run on this task has that correlation id; a retry issues a new one` on task 6195. `GET /api/items/6195/handler-runs` showed run 325 with `busyRetries: 1` and `lastAttemptUtc` (16:56:51) five minutes AFTER the `dispatched` event (16:51:44): the retry issued a fresh id, and only the first one is written to the activity log. So the activity-log id works only when `lastAttemptUtc` is still the dispatch time (no retry yet). Check `busyRetries`/`lastAttemptUtc` in `/handler-runs` first; if a retry happened, expect the 404 and fall back to one outcome comment (6195: comment 31741), no move, no scores. Re-runs started on demand by a human can hit this because the session starts after the first attempt was already counted busy.
