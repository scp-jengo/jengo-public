# TaskManager 4824 - Worklog evidence connectors (Git / Jengo Meet / calendar): refined, three gaps found

Task 4824 (JengoWork board 3, follow-up of 4370 / PR #273). Refined 2026-10-03: value 13, effort 21, risk 40, intent_confidence 62, status `refined`.

## What the ticket assumed vs what develop actually has

The ticket reads as "write three adapters that POST to /api/worklog/evidence". Verified on `origin/develop` (local checkout was 222 commits behind, read with `MSYS_NO_PATHCONV=1 git show/grep origin/develop`):

1. **The evidence endpoint has no dedupe key.** `WorklogController.CreateEvidence` always inserts. `ActivityEvidence` has no external id; the only idempotency is the 4376 `Idempotency-Key` header (per caller, 24h), which is not a stable per-source-event key. The unique index (ActorUserId, Source, ExternalId) plus an upsert is real new work, and the schema convention is `EnsureCreated` + guarded `TryExec("ALTER TABLE ...")` in `Program.cs`, not EF migrations.
2. **There is no consent gate.** The inference controller comment says "nothing is read from a source nobody connected" but nothing enforces it: any caller can push any Source for themselves. A per-person connection table and a server-side gate keyed on Source (not Kind, so agent evidence with other sources is untouched) is needed.
3. **The 4373 calendar doc contradicts the ticket.** `docs/worklog-calendar.md` says calendar events are "never evidence" and `countsAsWork:false`, while the 4370 engine weighs `calendar_event` at 0.6 and caps calendar-only sessions at 40. Resolution chosen: derive from the already-imported 4373 events only for connections the owner separately opts in (default off), and update the doc rule.

## Source facts that shape the connectors

- GitHub in TaskManager = one global `GitHub:Token` and per-board `RepoWatch.GitHubRepo`; there is no per-person GitHub identity. A self-declared login is unverified, acceptable only because output is suggestion-only and limited to repos of boards the person can access.
- Jengo Meet (repo jengo-live-meeting, default branch `master`): `attendance(meeting_id, person_id, spoke)` + `person.iam_subject`, `meeting.started_at/ended_at`. No per-person join/leave time is persisted (live `joinedAt` exists only in memory). So an attendance span is the whole meeting, and `person.iam_subject` = TaskManager `User.Subject` is the stable identity link (not display name). `GET /api/meetings` only lists live rooms; a past-attendance read endpoint has to be added in that repo.
- Pull (TaskManager asks only for connected people) was chosen over source-side push so nothing about unconnected people leaves Meet/GitHub.

## Reuse

- Before speccing "connectors that feed endpoint X", check three things on X: does it dedupe on a source key, does it enforce consent, and does a sibling doc already say the opposite about the same data kind.
- Fitting a 7-bullet Done-when plus technical notes under the 2485-char cap took six trim passes; put design rationale in the one comment, keep the description to checkable behavior.
