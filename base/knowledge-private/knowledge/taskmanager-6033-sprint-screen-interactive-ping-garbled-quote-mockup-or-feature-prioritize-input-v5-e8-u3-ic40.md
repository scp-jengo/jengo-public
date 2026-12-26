# TaskManager 6033: sprint screen "very interactive ... ping" - garbled quote, mockup instruction or feature? (2026-10-20)

Board 3 task 6033 (meeting 4OBHWB, a team member a team member) arrived at `prioritize backlog` under the TODO template. Treated as score-first triage: no worktree, PR or code.

Outcome: comment 30408 (ask first, details collapsed), `PUT status="prioritize input"` alone, then scores V5/E8/U3/IC40, then `assignees.add [1]`. Fresh GET confirmed all four plus the comment. A system comment ("[HUMAN-INPUT] ... nobody is assigned", 30409) appears when the status moves before the assignee is added; harmless.

## Why input and not schedule
- The quote has a missing verb ("the user can ... the sprints, sprints and coordinate, ping it with them", 09:19). At 09:26-09:29 a team member says "very interactive ... buttons ... clickable ... components" while talking about the HTML presentation (that is [[taskmanager-5989]] territory). The ticket's "nudge / coordinate assignments / track coordination state" is the connector's expansion, not a team member's words.
- The two readings differ by about 4x in effort (clickable mockup E2 vs real Ping E8), so the question blocks scoring.
- Ask was A (clickable mockup only) or B (Ping button to the task assignee), with B's shape stated so one reply settles it.

## Code facts (develop 28aa8a2a)
- `SprintsView.tsx` rows: title, lane badge, assignee name, outcome, remove button; click opens task detail. No ping, no reassign.
- `@name` in `MarkdownEditor.tsx` is a decoration only; nothing notifies the person.
- Notification service (task 5121) routes by responsibility role (`RoutingEventTypes.RolesFor`); there is no user-initiated "ping this person" event. A real Ping = new event type + a sprint endpoint + row button; reuse in_app/web_push, consent and quiet hours; never WhatsApp (incident 6003).

## Reuse
- For a meeting quote with a missing verb, read +-10 minutes of transcript: the surrounding talk can show it is a design instruction for the mockup, not a feature. See [[feedback-meeting-sourced-ticket-read-transcript-before-scoring-and-correlation-id-is-not-a-handler-run]].
- Sequence after the sprint-view PR #551 (grouping) and the Jengo-status badge; same file.
