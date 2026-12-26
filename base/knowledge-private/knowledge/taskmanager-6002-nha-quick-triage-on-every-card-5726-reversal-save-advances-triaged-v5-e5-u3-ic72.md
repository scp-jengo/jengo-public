# TaskManager 6002: hide the quick-triage controls outside prioritization, one "Save" that advances (triaged V5/E5/U3/IC72)

Date: 2026-10-20. Board 3, JengoWork. Dispatched with the TODO template while live status was `prioritize backlog` (score-first triage: no worktree, no PR, no code). Source: live meeting A8NAKO, the owner at 07:47-07:48 UTC (the transcript is the primary source; the ticket text is a faithful short version).

## What is on screen today (origin/develop)

- `frontend/src/QuickTriage.tsx` (task 5545): collapsible section with Value/Effort/Urgency inputs, the four buttons Someday/Soon/Next/Now (`TRIAGE_TARGETS`, Now = lane `todo`) and "Save scores only" (`humanView.triageSaveScores`).
- `frontend/src/HumanAttentionView.tsx` ~l.719: since task 5726 (commit 2b51ab7d, 18 Oct) the section renders on EVERY card; `showSchedule` is only true for `kind === 'schedule'` or chip `prioritize`/`refine`. Later stages (quote/execute/accept/obsolete) get the score editor without the schedule buttons. That is the "bleeds through" on an execute-input card.
- The card's own "Decide" button (kind `schedule`/`approval`) opens the slide-over; kind `decision`/`question` toggles the inline reply. So "Save scores only / Decide" is two different actions on one card.
- `api.quickTriage` = one v2 PUT with scores and optional `status` (a lane NAME), so scores + move is already atomic and gated.

## Why "Save advances" is not free

- `ConfidenceAdvanceService.OnScoreWriteInPrioritizedAsync` (task 5533) auto-advances prioritized -> schedule backlog only for AGENT writers (`if (!actorIsAgent) return`); a human Save must send the explicit status.
- The lane name differs per board (`prioritized` on the default factory boards, `prioritize ready` on board 3), so the client cannot hard-code the target; a server-side "advance" or a lane lookup is needed.
- `VerifyGateService.MissingScores` needs intent_confidence to leave prioritize; for humans `WorkflowActionService.ApplySkipAhead` resolves it as input with `AssumedConfidence` (manual-approval default), so the existing gate does not block a Save from VEU alone.
- Chips: SCHEDULE has no chip, schedule-hub cards count under `prioritize` (`HumanViewController.ChipOfStage`). "Prioritization context" therefore = chip `prioritize`.

## Transcript facts (what the ticket does not say)

- the owner: "Show the three prioritization options ... someday, soon, next, with the value, effort, and urgency scores" for a task that needs prioritizing; "I just want to see this thing and then Save, and then it goes to the next step. But if I'm not working on prioritizing, I don't want to see this. And this one is in execute input."
- Three options, not four: today's card also has Now (todo).
- Unclear: whether the same options should appear in the Jengo-strip drill-down task lists (07:47:34).

## Estimate

V5 / E5 / U3, intent confidence 72 (stored as sent, no hold, task hopped prioritize backlog -> schedule backlog on the status PUT like 5989/5998/5999). Rationale comment plus a transcript follow-up comment posted. Fix shape: gate `<QuickTriage>` on chip `prioritize`; in that context replace Save-scores-only with a pick-one-then-Save that sends scores + chosen lane; derive the forward lane per board; EN+NL strings; update `HumanAttentionView.test.tsx` and `QuickTriage.test.tsx` (5726 added cases that assert the opposite).

## Related

- 5726 (done): put the section on every card; this ticket reverses part of it on purpose.
- 5545: the original schedule-card quick triage.
- 5999 (same meeting): card callout shows the latest comment; neighbouring surface, separate fix.
- 5989: score values snap to 1,2,3,5,8,13; board 3 has no `prioritized` lane.
