---
title: TaskManager 5388 - the ClickUp-style status route already answers 403/422; the "HTTP 200 with err body" claim is a stale prompt note plus a client that hides the status code
source: JengoWork task 5388 (board 3, TaskManager), dispatched as TODO while the task sat in `prioritization backlog`, 2026-10-13
type: discovery
date_integrated: 2026-10-13
tags: [taskmanager, jengowork, clickup-v2-api, status-gates, triage, premise-check, stale-prompt-note]
relevance_to_jengo: a ticket (and the JengoWork notes baked into every dispatch prompt) say PUT /api/v2/task/{id} refuses a move with HTTP 200 + an err/gate body. Live and source say 403/422. Believing the note produces tickets for bugs that do not exist and makes agents distrust a healthy server.
---

# TaskManager 5388 - "HTTP 200 with err body" does not reproduce

## What the ticket claimed
Filed by Jengo as a follow-up to task 5335 (PR #318): on `PUT /api/v2/task/{id}` a transition-graph rejection and the `review_confidence` gate (testing entry) answer HTTP 200 with an `err`/`gate` body instead of a 4xx.

## What is actually true (verified 2026-10-13, live build 460 / aafb4a6 = develop)
- Real PUTs against the live server with the agent key, task did not move each time:
  - `status=done` -> **403** `{"err":"agents cannot move or create tasks in 'done' lanes ..."}`
  - `status=testing` / `status=acceptance` (scores empty) -> **422** `{"gate":"scores","missing":[...],"taskId":...,"reason":...}`
- `ClickUpV2Controller.UpdateTask` status branch returns `StatusCode(403, new { err })` for scope / allowed-transitions / terminal / backward / hold / policy / human-only-lane refusals and `UnprocessableEntity(VerifyGateService.ResponseBody(...))` for score, comment, checklist, deploy and auto-test gates. `CheckScores` gate 3 returns the `review_confidence` violation -> 422.
- `git log -S` shows the 403 for the human-only lane since 2026-08-12 (3271a62), the 422 score gates since 2026-09-05 (fb42dd9), the allowed-transitions 403 since 2026-09-29 (bfb5fc7). `git grep "Ok(new { err"` finds nothing in the API at all.
- The MCP server (`mcp-server/index.js api()`) throws on any `!res.ok`, so it cannot be the layer that turns a refusal into a success.
- Tests already lock it: `ScoreGateApiTests.Move_intoTesting_withoutReviewConfidence_is422_onAllPaths` includes `PUT /api/v2/task/{id}`; `ExecutionLaneGuardrailsApiTests` asserts a 403 mentioning "allowed transitions".
- The one genuine gap of that family (requires-input -> 422) is task 5335 / PR #318, still open on 2026-10-13.

## Where the wrong belief comes from
- jengo-agi's prompt notes (`Services/AgentCoordinator.cs` ~line 2769 and ~5466) state that `PUT status` to done/closed "still returns HTTP 200 with body {err...} - a 200 status code, NOT a success". Written 2026-08-22; the server returned 403 in source before that date, so the note was either wrong then (status hidden by the calling client) or stale since. Today it is wrong.
- The reporter of the 200 ("operating tasks 4980/4981 via the agent API key") most likely used a client or snippet that prints only the body. Never conclude "HTTP 200" without `curl -w "%{http_code}"`.
- The note's operational advice is still right (read the body for `err` before trusting a status PUT). Only the "it is a 200" claim is wrong. Suggested follow-up (not done here, base repo + prompt change needs its own PR): reword both places to "refused with 403/422 on current builds; always read the body".

## Triage handling (reusable)
1. Live `status` beats the dispatch label. This was a TODO-labelled dispatch for a task in `prioritization backlog`; the lane's own instruction (set Value/Effort/Urgency/Intent Confidence, move on; no Definition of Ready needed) was the real job, not implementation. Implementing would also have skipped the schedule stages.
2. Premise-check a bug ticket before scoring it: read the cited code, run `git log -S` on the claimed behaviour, and probe the live endpoint on a task you cannot hurt. A task with null scores is a safe probe: the scores gate refuses every forward move with 422 before anything moves; `done` is refused by the human-only lane. Never probe on a task whose scores would let the move through.
3. When the premise is false, do not invent Value/Effort/Urgency: they feed the priority score (Value x Urgency / Effort^2) and would be right for neither outcome. Set only the honest signal (intent_confidence, here 40), route to `prioritization input`, and give A/B/C options (propose obsolete / keep as tests-only / tell me which client saw the 200).
4. Agent writes of a confidence score below the board threshold (default 80) park the task on an advance hold; setting it in the same PUT as the status move avoids the agent fencing itself out of its own move.

## Links
- Task 5335 / PR #318 (requires-input 422): knowledge note `jengowork-testing-status-server-blocked-review-is-ceiling.md` documents the earlier belief that the server hides gates behind a 200.
- `jengowork-agent-testing-lane-gate-blocks-status-put-globally.md`
