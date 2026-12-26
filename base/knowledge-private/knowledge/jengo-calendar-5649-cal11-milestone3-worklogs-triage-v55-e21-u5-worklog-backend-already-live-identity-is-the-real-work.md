---
title: Jengo Calendar 5649 (CAL-11) - Milestone 3 werklogs + Jengo Work/Meet; triaged V55/E21/U5/IC80, the worklog backend is already live, per-user identity is the real work
source: JengoWork task 5649 (board 93, Jengo Calendar), catch-up-sweep dispatch run 1076, session agent-a170d8, 2026-10-23
type: discovery
date_integrated: 2026-10-23
tags: [jengo-calendar, jengowork, prioritization-lane, worklog, timers, jengo-meet, triage]
relevance_to_jengo: whoever refines or implements CAL-11 starts from this map instead of re-reading Calendar, TaskManager and Meet; whoever scores a sibling Calendar card knows the pre-filled scores were not trusted blindly
---

# 5649 - CAL-11 Milestone 3: werklog timers, planned-vs-actual, Jengo Work/Meet link

## What the dispatch was
Catch-up-sweep (`prioritization backlog -> prioritization backlog`). Card arrived pre-filled V55/E34/U5/IC75 with one human comment (the Calago pattern from meeting ZH97NJ: task sidebar, drag = plan, start/stop button = work registration, management overview per person per project with hours and earnings). I checked the repos and moved only effort (34 -> 21) and intent confidence (75 -> 80). Landed in `someday` through the all-scores rule, as for the sibling 5648.

## What already exists (verified, not assumed)
- **Calendar `origin/develop`** (`owner/jengo-calendar`, local clone `<jengo-root>-calendar`, 12 commits behind origin on `main`): task sidebar + drag-to-schedule are built (commit eb00e1c): `Services/JengoWorkService.cs` (server-side proxy, `JengoWork:ApiKey` tm_ key, `JengoWork:Boards`), `/api/work/tasks`, `/api/work/users`, `ScheduleModal.tsx` (work block or meeting + invitees). The "meeting" mode creates a **Google Meet** link (`conferenceSolutionKey hangoutsMeet`), not a Jengo Meet room. The event description carries the task id/url as free text only.
- **TaskManager worklog is live** (live is v880, `GET /api/worklog/whoami`, `sessions/running`, `reports/overview` all 200): `POST /api/worklog/sessions` + `POST sessions/{id}/end` + `GET sessions/running` (timer state), entries with `workItemId`/`boardId`/`clientTenantId`, `GET reports/effort?groupBy=person|task|board|client|week|month&boardId=&from=&to=` (the exact answer to "hours a team member spent on a client project this week"), `reports/costs` (admin, hours x rate snapshot = the "verdiensten per uur" of the Calago pattern), period summary, billing, Idempotency-Key, `tm_` keys with scopes `worklog:read|write|billing`. Docs: TaskManager `docs/worklog-api-mcp.md`, `docs/worklog-reporting.md`.
- **Jengo Meet** (`jengo-live-meeting`): `GET/POST /api/meetings` (live rooms), `GET /api/attendance?subject=&from=&to=` (read, used by TaskManager's Meet evidence connector, `docs/worklog-evidence-connectors.md`). No scheduling API.

## The non-obvious parts (why E21 and not 13)
1. **Identity.** Calendar uses one shared tm_ agent key. Worklog books every write as the key's own user; an agent account gets 403 on `human_entered` time; naming another actor needs an admin key. A timer for a team member must be booked as a team member: per-user personal `worklog:write` keys, or the IAM OIDC token Calendar already holds if TaskManager accepts it (unchecked). If neither works the card is back at E34. Do not book human timers through the agent key as `agent_measured`.
2. **Report visibility.** `reports/effort` for non-admins returns only the caller's own row for `groupBy=person` (viewer scope self-only), and for admins "all people, confirmed work only". A timer's entry must be confirmed before it shows in someone else's numbers, so the example question returns 0 until a team member confirms.
3. **Planned-vs-actual** needs a structured task-to-event link (Google `extendedProperties`), not the description text. CAL-13 (declaration) and CAL-14 (balances, merged) already do planned vs declared for employer shifts; this card is the task-work equivalent and must not duplicate them.
4. **"Link to Jengo Meet"** has no scheduling counterpart. Smallest useful reading: store the Jengo Meet meeting id on the event, let the existing Meet evidence connector attribute the hours.
5. Depends on CAL-10 (multi-tenant, 5648) for who may see whose hours.

## Suggested split at refinement
(a) timers + per-user identity, (b) planned-vs-actual + report view + one MCP hours tool next to the 8 CAL-12 tools (`CalendarMcpToolProvider`), (c) Jengo Meet link.

## Mechanics (same as 5648 / 5663)
Order that worked: PUT value/effort/urgency (IC left 75, stays in lane) -> `POST /api/items/5649/handler-outcome` with the prompt's `sh-` id, no `transition` (200, run `completed`, comment 33064) -> `PUT status=prioritized` (200, no `err`, chained to `someday`, server comments 33065/33066) -> `PUT intent_confidence=80`. REST via a python helper, key from `vault-api.py get taskmanager`, `MSYS_NO_PATHCONV=1`. The dev disk was at 311 MB free: a plain `git clone` of the knowledge repo died mid-checkout ("No space left on device", staged deletions), so push from `--depth 1 --filter=blob:none --sparse` instead and never commit a half-checked-out clone.

## Links
- jengo-calendar-5648-cal10-milestone2-multitenant-triage-v55-e34-u5-iam-members-endpoint-manager-only-calendar-needs-own-membership-mirror.md
- jengo-calendar-5730-ai-chat-and-mcp-oauth-triage-v34-e21-u5-oauth-port-lacks-apikey-rows.md
- jengo-calendar-5652-cal14-pipeline-merged-deployed-acceptance-during-todo-verify-plus-sandbox-recipe-plus-vacuous-python-c-drop.md
