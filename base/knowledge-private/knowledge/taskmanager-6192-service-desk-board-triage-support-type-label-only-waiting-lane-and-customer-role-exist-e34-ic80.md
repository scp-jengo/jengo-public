# TaskManager 6192 - service desk board triage: what already exists, what does not

Task 6192 (board 3, meeting 6SS8RT 2026-10-21, the owner + a team member) is the third board type "service desk": a user-facing ticket workflow (AI triage, self-service fix, escalation to a dev task, user confirmation before close). It arrived pre-seeded V55/E21/U13/IC85 by the ChatGPT connector (activity log: only `created`, no score events). Triage result: V55 / E34 / U13 / IC80, comment 31248, `PUT status=prioritize ready` returned 200 with no `err` and the task read `schedule backlog` straight away (auto-advance, same as 6190). No handler run (`handler-runs` = `[]`).

## What the code already has (origin/develop at d37eb53f)

- `BoardTypes.Support = "support"` (Models/Entities.cs, tasks 5264/5266). It is a label only: `DefaultBoardFactory` maps Support and NonCode to the legacy swimlane template, so there is no ticket workflow behind it.
- `WaitingLane` (task 5544, Services/WaitingLane.cs): a Waiting lane keyed on `WorkItem.WaitingForTaskId`, resumes when every blocker is resolved. This is the natural mechanism for "ticket waits until the dev task is solved and deployed". Open: it resumes on "finished", not on a production deploy event.
- A tenant-scoped `customer` IAM role (`ResponsibilityAccess.IsCustomerUser`, `IsCustomer`/`TenantId` scoping on the ClickUp-v2 controller). Base for the user-view portal, but no intake page, inbox or conversation exists.
- No ticket entity, no per-ticket chat, no form intake. The coaching platform (CoachOS) has comparable chat/feedback.

## What the meeting says that the ticket text lost (transcript 07:51-08:17 UTC, plus the owner's comments 31244 and 31247)

- Chat is three-way per ticket: submitter, Jengo, and a supervisor who can step in. Team must see exactly what the user wrote.
- Reuse the CoachOS chat as a GENERIC shared component, not a copy.
- When the user has supplied all information the ticket moves lane and then follows the normal JengoWork flow; the user closes it themselves.
- Per-project ticket split is the starting point ("we can look at that later").
- the owner: "This service board is basically a complete set of apps in Jengo" - the reason Effort went 21 -> 34.

## Open questions for refinement

1. Ticket = normal WorkItem on a support board, or a separate Ticket entity?
2. User = external customers, internal staff, or both (the meeting opened with an internal expired-login incident)?
3. "Deployed" for the wait = merged, or the production deploy event?

Related: 6190 (Project container), 6191 (epic boards), 6187 (agent support desk design doc, board 1). Method notes: score-first triage on board 3 snaps to 1,2,3,5,8,13,21,34,55; get the live transcript with `get_transcript(<CODE>)` before choosing Intent Confidence; re-read the comment list right before posting (the owner's 31247 landed 54 s before my comment and confirmed my two "missing" points).
