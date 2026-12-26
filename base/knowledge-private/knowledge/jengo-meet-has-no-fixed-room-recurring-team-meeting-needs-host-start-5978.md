---
title: Jengo Meet has no fixed or recurring room - a "recurring team meeting" ask is a calendar series plus a host-started meeting (task 5978)
tags: [jengo-live-meeting, jengo-calendar, recurring-meeting, refinement, jengowork, company-tasks]
task: 5978
date: 2026-10-20
---

# Recurring team meetings: what the tooling can and cannot do today

Task 5978 (Company Tasks board 40, from live meeting A8NAKO) asked for regular daily/evening team meetings with trainings and listed the action item "set up recurring Jengo Meet room or calendar invite". Checked against the code before writing the spec:

- `jengo-live-meeting/server.js` `POST /api/meetings` calls `generateId()` (random 6 characters) for every meeting. There is no way to ask for a fixed code, and a room nobody joins is "retired by the reaper". So a permanent "team room" does not exist; it would be a feature request.
- What does work: the host starts a meeting at the agreed time and the team joins from the open-meetings list (`GET /api/meetings`, tenant-scoped), or from a shared link. A recurring Google Calendar series carries the time; the Jengo Meet calendar page is read-only (Google scopes read-only, a test keeps them that way), so Jengo cannot create or edit the series itself.
- Jengo Calendar (owner/jengo-calendar) is the intended future home for recurring series, but its recurring creation was not mature at the time, so do not point a team rhythm at it yet.

## Reuse
- A refinement of any "recurring meeting / standing call" ticket: name the host-start + calendar-series workaround in Technical notes and treat a fixed room as a separate feature, instead of promising a room that cannot exist.
- Cadence/time of a team rhythm is the owner's call and nothing may be sent to a team member before he approves (outbound-messaging rule), so such a task goes to `needs input` with an A/B/C proposal, not `refined`.
- Tooling note: `mcp__jengo-meeting__get_transcript` works on a LIVE meeting code (A8NAKO) while the meeting is still running; `search_transcript` is keyword-style (long natural-language queries returned nothing, single words like "trainings" worked).
