---
title: jengo-live-meeting attendance by session subject - why the subject goes in a sidecar and not in the transcript front matter
source: JengoWork task 6160 (refinement handler run, 2026-10-21); follow-up of PR #118 / PR #120 (task 6150, 4824)
type: discovery
date_integrated: 2026-10-21
tags: [jengo-live-meeting, attendance, iam, person, front-matter, sidecar, tenant, refinement]
relevance_to_jengo: anyone changing how a meeting records who attended, or adding per-person data to a saved transcript, hits the same three constraints
---

# Attendance must follow the signed-in subject, not the typed name

## Finding
`GET /api/attendance` reads `person.iam_subject`. The only writer is the IAM callback (PR #120), which claims a person row BY DISPLAY NAME. Everything downstream is name-keyed: the WebSocket `join` message `name` (browser `jengoLiveName`) -> `room.attendees` -> `participants` / `speakers` in the transcript front matter -> `backfillOne()` -> `setAttendance()` -> `upsertPerson()` on `normalised_name`. `setAttendance` DELETEs and rebuilds the meeting's attendance from those names at every re-index, so a subject link written anywhere else is wiped unless it is in the file the index is rebuilt from.

## Three constraints that shape any fix
1. **The .md is the source of truth, the index is derived.** New data has to be on disk next to the transcript or the next `ensureFresh()` / boot backfill loses it.
2. **Not in the front matter.** `readMeetingMeta()` reads only the first 2048 bytes and takes the tenant from them (`fileOutsideTenant`, tenantOfMeetingCode fallback); a longer block pushes the closing `---` out of reach and the tenant isolation silently degrades. `saveTranscript` already moved assistant usage to a `.assistant-usage.json` sidecar for the same reason. Also `GET /api/past-meetings/:filename` serves the raw .md to every workspace member, so an IAM subject in the front matter is handed out.
3. **Live rooms persist through a whitelist.** `lib/live-rooms.js` `serializeRoom` / `rehydrateRoom` list every persisted field by name; a new room field that is not added there is lost on a restart mid-meeting (task 3667).

## Identity by typed name is spoofable
Matching a person by typed display name alone (ignoring the authenticated subject) means anyone who types the same name as a signed-in person can be credited to that person's row. General lesson: key attendance on the authenticated subject wherever one exists, and keep name-only speakers separate.

## Other facts worth keeping
- The cookie's `personId` is a database-local id: null when the sign-in link failed, absent in sessions from before PR #120, wrong after a DB rebuild. Key on `sub` and look the row up at index time.
- Legacy typed-name person rows come from transcripts, so they have no e-mail and no subject; "merge by e-mail" cannot link them.
- Two people typing the same name make speech lines unattributable by name; record attendance per subject and leave those lines name-keyed.
- Test harnesses already exist: `test/iam-person-link.test.js` (stub IAM, real callback), `test/meeting-control.test.js` (WebSocket join with a minted cookie header), `test/summary-delivery-on-end.test.js` (join / typed / end, IAM off).

## Cross-connections
- `jengowork-handler-run-correlation-id-never-reaches-session-statehandler-envelope-mismatch-5958.md` (this refinement run hit the same outcome-endpoint 404; handled as comment-only).
