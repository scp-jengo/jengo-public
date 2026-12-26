TaskManager cross-board Testing/Acceptance overview undercount (task 4454, PR #220)
====================================================================================

Reported symptom: the "All Tasks" screen filtered to Testing+Acceptance showed 2
items while 248 real tasks sat in those lanes across boards. Two independent,
narrow frontend bugs in `frontend/src/TaskFilterBar.tsx`'s shared
`useTaskFilterState` hook (used by both the All Tasks screen, persist=true, and
CalendarView, persist=false):

1. Role-based lane preselection treated a lane ABSENT from a role's
   `VisibleLanes` dict the same as an explicit `"drop"`. Every one of the 5 live
   seeded roles was missing at least one of testing/acceptance from that dict
   (Tester had no `acceptance` key; Product Owner had no `testing` key at all).
   Fix: `laneNameOptions.filter(name => role.visibleLanes[name] !== 'drop')`
   instead of `Object.entries(role.visibleLanes).filter(mode==='full')` - only
   an explicit drop excludes a lane now; an unlisted one defaults to visible.

2. Task 4351's server-persisted filter preference (`Users.AllTasksFiltersJson`,
   `/api/auth/filter-preferences`) saved a "select all boards/lanes" choice as a
   literal id/name list. A board or lane created AFTER that save silently
   stopped appearing on reload - "select all" quietly degraded into "these N
   specific ones from back then", with no reset and no visible indicator beyond
   an easy-to-miss `filterLabel()` summary. Fix: when the current selection
   equals the live default at save time, persist `null` for that field instead
   of the id/name list, so it keeps resolving to the live default (tracking new
   boards/lanes) rather than freezing.

Investigation method worth reusing: rather than guessing from source alone,
copied the LIVE production SQLite DB read-only over SSH (paramiko, per
zero-tolerance Rule 4) to a scratch file on the same server and queried it
directly - board count/IsActive, swimlane Name/LaneKind/Automated distribution,
Users/IamRoles/BoardAccess grant counts, and the live seeded Roles table. This
ruled out several plausible-sounding hypotheses (lane-name drift across boards,
inactive-board filtering, `handling=human` excluding automated testing lanes,
admin-vs-BoardAccess permission scoping) with real numbers before settling on
the actual mechanism - each ruled-out hypothesis took ~2 min via SSH+sqlite3
vs. a much longer guess-and-check cycle purely from source reading.

[[taskmanager-deploy-location-appsettings-local-hand-maintained-1732]] has the
SSH/host details this reused (live DB on the prod host) - not
previously documented as usable for a live read-only diagnostic query, only for
config edits. Worth generalizing: any TaskManager bug report citing a specific,
surprising LIVE NUMBER (a count, a total) is often faster to root-cause via one
read-only `sqlite3`-over-SSH query on a copied DB file than via source alone.

A caught orphan: `Users.AllTasksFiltersJson` exists as a real column in the
live DB but its actual property/reference in the current codebase is under a
different route (`/api/auth/filter-preferences`, task 4351) that only landed on
`develop` - the FIRST grep pass (against a stale `main`-branch base-repo
checkout) found nothing and briefly looked like dead/orphaned data. Always
confirm which branch a local base-repo checkout (no worktree suffix) is
actually on before trusting a "not referenced anywhere" grep result on a repo
with a `develop`/`main` split - `git branch` first, or just always grep inside
a fresh worktree off `origin/develop` instead of the ambient base clone.
