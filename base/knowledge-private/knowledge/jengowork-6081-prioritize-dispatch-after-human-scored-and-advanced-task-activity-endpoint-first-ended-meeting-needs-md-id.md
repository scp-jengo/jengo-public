# JengoWork 6081: prioritize-lane dispatch arrived after the owner had already scored and advanced the task

Date: 2026-10-21 (dispatch 2026-10-20T23:00Z). Board 3 (Jengo Work), task 6081 "Onboard a third party to Jengo Cloud Workspace", meeting-sourced (Q55ZGI).

## What happened
- The prompt said `draft ready -> prioritize backlog`, "set Value/Effort/Urgency/Intent Confidence, comment, move to prioritized". By the time the first GET ran, the task already carried V5/E8/U5/IC80.
- `GET /api/items/6081/activity` (returns JSON; `/api/items/{id}` itself returns the SPA HTML) showed why: the owner, through the ChatGPT connector API key, did `draft -> draft ready` and set value/effort/intent_confidence in one edit at 23:00:16, then moved `prioritize backlog -> prioritize ready` at 23:01:05 and `schedule backlog -> schedule ready` at 23:01:57. Two minutes later the task was in `refinement backlog`. `handler-runs` showed run 195 for the schedule lane, not for prioritize.
- Nothing was left for the prioritize lane to do: the scores were a human's and the lane had been passed. I wrote no scores, made no status move and posted one comment with what the earlier lanes would not have found (the same goal is already refined as the board 31 a third party VPS ticket 6047, waiting on input).

## Pattern
1. First call of any prioritize/schedule dispatch: `GET /api/items/{id}/activity`. If a human already moved the task past the dispatched lane, or set the scores, the dispatch is moot. Do not overwrite a human's scores (intent_confidence especially) and do not move the task.
2. Then spend the session on the one thing the next handler would otherwise redo: the board title scan for an overlapping ticket on the other boards (list 3 and list 31, `include_closed=true`, pages 0-5, regex on the topic words). Here it found 6047/6046 in two calls and saved the refinement pass a re-derivation.
3. One comment, TL;DR first, title links, ASCII only. Verify count and that scores/status did not change.

## Transcript tooling correction
`get_transcript(<CODE>)` only works while the meeting is live. For an ended meeting it answers `No live meeting with id "Q55ZGI"`. Use `search_transcript("<keyword>")` (it returns `meetingId` like `meeting-Q55ZGI-2026-10-20.md`), then `get_transcript("meeting-Q55ZGI-2026-10-20.md")`. The transcript confirmed the ticket text word for word and added nothing on server specs or OS.

Related: taskmanager-score-pass-rationale-comment-must-use-scale-values-server-snaps-4-to-3-6-to-5-5989.md, jengowork-handler-run-correlation-id-never-reaches-session-statehandler-envelope-mismatch-5958.md, jcw-a third party-vps-6047-onboarding-ticket-claimed-deps-met-allowedemails-share-one-workspace-user-sibling-refine-race.md.
