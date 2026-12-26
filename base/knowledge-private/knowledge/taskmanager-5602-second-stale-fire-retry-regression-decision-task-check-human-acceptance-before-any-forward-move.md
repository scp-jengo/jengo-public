---
title: Second stale-fire-retry regression (task 5602): a closed DECISION task, and `execute ready` is NOT a safe way out of `execute backlog`
source: JengoWork task 5602 TODO dispatch, 2026-10-19 (board 3)
type: failure-mode
date_integrated: 2026-10-19
tags: [taskmanager, jengowork, fire-retry, misfire, lane-transitions, human-acceptance, decision-task]
relevance_to_jengo: A TODO dispatch whose context says "acceptance -> execute backlog, moved by Automatic fire retry" is a regression of a finished task. Check human_acceptance FIRST; park in the human-input lane, never walk forward.
---

# What happened

Task 5602 ("decide whether approving a held task should raise its confidence scores") had a needs-input
ask (A: close as covered by the earlier monitor fix / B: build the bump). the owner answered "A" and the
task was marked `human_acceptance = tested_accepted` minutes later. Days later the dispatch read
"Transition: acceptance -> execute backlog, moved by Automatic fire retry (task 5524)" - the same stale
retry that regressed task 5621 earlier the same day, see
`taskmanager-5621-stale-fire-retry-slid-accepted-task-back-to-execute-backlog-duplicate-pr-closed.md`.

The TODO prompt says "move to review / testing". On board 3 neither exists as a bare status
(`PUT status=testing` -> HTTP 400 plain text `status 'testing' does not exist on this list`, body is not JSON).
`PUT status=acceptance` from `execute backlog` -> HTTP 403 `{"err":"transition ... not in the allowed
transitions configured for this lane"}`. The allowed exits are blocked / execute input / execute approval /
execute ready (read them from `GET /api/boards/3/swimlanes` -> `allowedTransitions`).

# The mistake (do not repeat)

I read "the owner chose A, nothing to build" as "execution finished" and moved to `execute ready`. That
lane auto-advanced the task within seconds into `review backlog`, an AUTOMATED intake lane, i.e. it
re-armed the review pipeline on a task that was already accepted. I noticed only after reading the 5621
note (which I should have grepped before the first status move). Recovery: from `review backlog` the exits
are execute backlog / review input / review ready; I parked in `review input` (human-input lane) with the
`**What I need from you:**` line and assigned the owner (`{"assignees":{"add":[1],"rem":[]}}`). The window in
which a review dispatch could have started was about 3 minutes.

# Rule

1. On any TODO dispatch, read `human_acceptance` from `GET /api/v2/task/{id}` before choosing a status. If it
   is `tested_accepted` (or the transition context says "moved by Automatic fire retry"), the task is a
   regression, not work: do not implement, do not walk forward through lanes.
2. Do the useful verification (here: re-ran the 29 ConfidenceAutomationApiTests on a throwaway
   `origin/develop` worktree, including the approve -> sweep -> task-stays test), post ONE comment, then park in the
   current phase's `* input` lane (not automated) and assign the human. `* ready` lanes are walk-forward
   lanes on this board: they chain into the next phase's automated backlog.
3. Decision tasks (Done-when = "human chose A or B") are the same family: once the human answered, there is
   nothing to build and nothing to review.

# Side facts worth keeping

- PR #410 (task 5599) fills NULL review/test confidence with the board threshold on acceptance entry and had
  patched this very task to 80/80 retroactively. Those two scores are fill values, not real signals.
- The covering behaviour (accepted-score record + monitor skip) lives in `ConfidenceStages` /
  `ConfidenceAdvanceService.OnHoldApprovedAsync` on develop; a later change (PR #457) also records the accepted score on
  a human forward move with no hold active.
- The sibling ticket asking for the same bump was already `obsolete`; no follow-up needed.

# Candidate harness fix (not made: shared jengo-agi checkout, no orchestration rebuild without permission)

`BuildTodoTaskPrompt` should carry a STALE-FIRE-RETRY-REGRESSION short-circuit: "if the transition context
says `acceptance -> ...` moved by Automatic fire retry, or `human_acceptance` is set, verify, comment, park
in the phase input lane, assign the human, emit HUMAN_ONLY". The retry mechanism itself (task 5524) should
check that the task is still in the lane the fire was for before moving it.


# Update 2026-10-20 - third dispatch, this time "review input -> execute backlog" (moved by a team member a team member)

- State when dispatched: `human_acceptance = tested_accepted` (set 2026-10-15), option A answered by the owner, develop head still 73fd6199 (the SHA of the 29/29 run above), no PR naming 5602, nothing left to build. a team member had pasted the option-A text three times as comments in the minutes before the move. Whether the move was his manual drag or an automatic return-on-reply (or another retry attributed to him) is NOT established, so do not call it a fire-retry regression without checking.
- The session therefore did not repeat the walk-forward mistake above: one comment led with `**What I need from you:** Drag this task to Acceptance (or Done); ...`, then `implementation_confidence` 85 -> 80 (not below the board threshold 80, so no advance hold; `advance_hold_stage` stayed null), then `PUT status=execute approval`. Read back: status, newest comment, no hold.
- Why `execute approval` instead of `execute input`/`review input` this time: from `execute backlog` the agent exits are only blocked / execute input / execute approval / execute ready; `execute input` and `blocked` can leave only to `execute backlog` (the dispatch loop that just happened), while `execute approval` can also leave to `execute ready`. This is a judgement call, not a proven improvement: a human can still drag the card to `execute backlog`. Outcome (does the next dispatch come back?) unknown at time of writing - check the comment count on 5602 after 2026-10-20.
- For work that is covered/redundant (not decided-and-accepted) the established disposition is a `accept obsolete` proposal, see `taskmanager-5541-bump-confidence-on-approve-already-covered-by-accepted-score-propose-obsolete-not-build.md`.


# Update 2026-10-20 (later) - fourth dispatch: the "Automatic fire retry" was the owner's own drag after an `approve`

- Evidence (read `GET /api/items/5602/activity`, not the prompt's "Moved by"): the owner commented `approve` in `execute approval` at 07:43:35 and dragged the card `execute approval -> execute backlog` himself 17 seconds later (channel `session`). The retry only replayed that event and jengo-agi assigned the agent. Same label trap as the 5670 note: the label names the retry, not the person.
- What the human did is the board's own flow: an `approve` in an approval lane is a go-ahead, and the lane's exits are `execute backlog` / `execute ready`. A park in `execute approval` therefore invites exactly this reply-and-drag, so a second park would have looped again.
- Routing that ended the loop: with an explicit human `approve` on record, `PUT {"status":"execute ready","implementation_confidence":80}` is the sanctioned walk-forward (HTTP 200, no `err`), unlike the unprompted walk-forward of 19 Oct. It auto-advanced to `review backlog` within the same response; `human_acceptance` stayed `tested_accepted` and no advance hold appeared. Check next dispatch: does the review lane close it out at Acceptance, or bounce it?
- Live proof for decision A, new this time: from 16 Oct (hold approved) to 20 Oct the task sat at intent_confidence 45 (< 80) through six lane moves and the activity log shows no new `advance hold set` after the approval. That is the 5522 accepted-score record working on a real task, stronger than the 29-test run. develop head was still 73fd6199.
- Rule refinement: park in the phase `* input`/`* approval` lane when there is NO human instruction; once a human has answered `approve` (or A/B) in that lane, walk forward one lane and say so in the comment. Do not park twice.
