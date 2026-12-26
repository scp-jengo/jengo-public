---
title: TaskManager Worklog four-eyes (task 4687, PR #278) - how it was built, and the process lessons that were not obvious
source: JengoWork task 4687 (board 3, TaskManager), TODO implementation session 2026-10-04
type: discovery
date_integrated: 2026-10-04
tags: [taskmanager, worklog, four-eyes, separation-of-duties, self-heal, backfill, mcp-tests, playwright, legacy-db, task-4687]
relevance_to_jengo: any later rule on who may confirm/approve worklog time or billing builds on the same snapshot + verdict design; the legacy-boot proof and the two test-harness traps recur on every TaskManager schema/DTO change
---

# Worklog four-eyes (4687): design as built

Follows the refinement note `taskmanager-worklog-four-eyes-4687-refined-after-decision-only-admins-see-others-entries-split-loses-confirmer.md` (its code facts were all confirmed on develop).

## Core Claims
1. **Two halves, one rule.** Enforcement (board switch on, caller is a preparer -> 403 `four_eyes_required`) lives only in `WorklogController.Transition`, the sole writer of `approved` (REST and MCP both land there). The verdict (`fourEyesUpheld` on every approved entry) is derived from who actually approved, never from the board's current switch, so it is correct with the switch off, without a board, and after the switch is flipped later.
2. **Snapshot, not audit-derivation.** Split writes no transition row for the parts and merge resets `CreatedByUserId`, so deriving "who prepared" from audit rows would need a lineage walk on every read. `TimeEntry.PreparedByUserIds` (CSV) + `ApprovedByUserId` are written at the moment they happen. Effective preparers = snapshot UNION (for human-entered time) the row's own creator + owner, so a creation path that forgets the snapshot still protects. Machine time: the snapshot holds the confirmer, replaced on every real confirmation (a hop into confirmed that is not the revoke from approved) and cleared when an edit demotes confirmed -> draft. Split copies it; merge unions the sources' sets (human: always; machine: only if the merged state is still confirmed).
3. **Fail closed.** An approved entry with no recorded approver reads as NOT upheld. The one NULL-only, idempotent backfill (`WorklogFourEyes.Backfill`, run every boot) restores approver from the last approve audit row and confirmer/original enterers through the `created` rows' `RelatedTimeEntryId` / `DetailJson.mergedFrom`.
4. **Schema ordering rule (30-09 outage class).** The Boards column is `TryExec`'d next to `VersionUrl` (before the PublicId backfill's Boards query); the TimeEntries columns right after the TimeEntries CREATE TABLE and before any EF query over it; the backfill after TimeEntryAuditLogs exists.
5. Admin-only switch reuses `IamAuthorization.MayOverrideDataGates` (admin and not an agent user); a missing `enabled` is a 400 so a typo cannot switch the control off. Seeding two distinct "human admins" in tests is trivial: a User row with IsAgent=false plus an unscoped key; a worklog-scoped key gives the non-admin human.

## Process lessons (not obvious)
- **Prove a self-heal + backfill on a legacy-shaped DB**, not only a fresh one (`EnsureCreated` already has the columns, so a fresh boot proves nothing): boot the new build on a scratch DB and create data through the API, stop it, `ALTER TABLE ... DROP COLUMN` the new columns with Python's sqlite3 (3.35+), boot again, assert the self-heal re-added them and the backfill restored the values. Kill only the recorded PID.
- **The MCP completeness tests parse the C# record parameter list naively** (`public record EntryDto(...)` split on commas up to the first `;`): an inline comment with commas inside the record breaks `the EntryDto shape carries every field...`. Put the comment in a `///` summary above the record. New MCP output fields also need the ENTRY fixture updated (the fixtures are asserted complete) and are best `.optional()` so a tool call survives an API that predates them.
- **A new component that fetches in `useEffect` inside a panel whose test mocks only some `api` functions** throws synchronously (`api.x is not a function`) and takes the whole panel down: 34 `TaskDetailPanel` tests failed until the call moved into an async function with try/catch (the same shape as `WorklogTimerButton.refresh`). Decorations must never crash the panel they decorate.
- **Playwright against a scratch instance with an API key**: add the Authorization header with `ctx.route(BASE + '/**', ...)` (only your own origin) - a context-wide header leaks to the font CDN and floods the console with CORS errors. A server-confirmed controlled checkbox updates after the PUT, so `check()` fails its immediate state assertion; use `click()` + `wait_for_function`.
- Foreground waiting on a long test run: `until grep -q ... ; do sleep 5; done` as the Bash command works (a leading `sleep N` is blocked); arming several Monitors on the same condition just produces several identical notifications.
- Lane gates hit again: `todo -> review` is 403 (not an allowed transition), the route is the score PUT, then `busy`, then a comment, then `review` (known: `taskmanager-4029-sprint-entity-already-on-develop-todo-review-needs-busy-plus-comment.md`).

## Cross-connections
- `taskmanager-worklog-four-eyes-4687-refined-after-decision-only-admins-see-others-entries-split-loses-confirmer.md` (the facts and the three unconfirmed readings)
- `taskmanager-badge-clipped-by-overflow-plus-playwright-header-auth-1526.md` (Playwright header auth, per-board admin toggle precedent)
- `taskmanager-4029-sprint-entity-already-on-develop-todo-review-needs-busy-plus-comment.md`
