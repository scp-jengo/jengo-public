# JengoWork board-migration record marker task convention

When a ClickUp board is migrated to JengoWork, the migrating session leaves a
marker task behind in the *target* JengoWork list, named exactly
`Migration record: <Board> from ClickUp to JengoWork`, sitting in `acceptance`
status (agents can't move to `done`, so this is the highest resting status
available). Its description states the source ClickUp list id(s), the target
JengoWork board id, the migration date, and how many active tasks moved
(done/obsolete history is left behind in the archived ClickUp list, not
migrated). Confirmed example: JengoWork board 58 ("Linzi"), task #2860,
migrated 2026-09-06 from ClickUp list 901216720681.

## Why this matters

A task can ask "check whether board X has already been migrated to JengoWork,
and create a task for it if it hasn't" without naming the target board id —
the owner's own phrasing on task 755 was "not sure, in fact that board should
be migrated to jengowork, make a task for it if that hasnt happened yet."
Before creating a duplicate migration task:

1. `GET /api/v2/team/{team_id}/space` -> `GET /api/v2/space/{space_id}/folder`
   to list every JengoWork board by name (folders group boards by area, e.g.
   "Company Software", "Infrastructure").
2. If a board with the target name already exists, `GET /api/v2/list/{id}/task?include_closed=true`
   and look for a task named `Migration record: ... from ClickUp to JengoWork`.
3. If found: the migration already happened. Cite the record task's id/date
   in your comment and do NOT create a new migration task.

This resolved task 755's second open question in one API round trip instead
of guessing or creating a redundant task.

## How to apply

Any task whose ask includes "migrate board X to JengoWork if it hasn't
happened yet" — check for the marker task first, by board name, before
creating new work. The same marker-task convention is presumably used for
every other board migrated this way (dated 2026-09-06 in this instance);
grep sibling lists for the same title pattern if auditing migration
completeness across multiple boards at once.

See also [[jengowork-863-duplicate-relocation-race-conflicting-canonical]]
for a related but distinct JengoWork relocation-duplicate pattern (task
IDs moved between trackers, not whole boards).
