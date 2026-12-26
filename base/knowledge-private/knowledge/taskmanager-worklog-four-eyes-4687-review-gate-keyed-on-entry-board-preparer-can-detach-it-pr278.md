# TaskManager worklog four-eyes (4687, PR #278): the gate is keyed on `entry.BoardId`, and the person it constrains can rewrite that field

Review of PR #278 (2026-10-04, review_confidence 55, CHANGES REQUESTED). Everything the ticket lists was built and tested
(217 Worklog tests, full API suite 1131 pass with the same 4 failures as clean develop, `tsc -b`, vitest, mcp-server 54/54,
legacy-DB boot with correct backfill). One real hole survived all of it.

## The finding
`WorklogController.Transition` refuses an approve when `IsPreparer(entry, UserId)` and the entry's board has the switch on
(`RequiredForBoardAsync(_db, entry.BoardId)`). `BoardId` is an attribute of the entry, and `UpdateEntry` (PR #265, merged the
same day) lets the preparer rewrite it: `BoardId: 0` clears it (a work-item entry first needs `WorkItemId: 0`). `ClientTenantId`
is NOT cleared by that, so the entry keeps its client.

Live repro on the PR head (throwaway xUnit test against the real controllers, removed afterwards): board bound to a tenant,
four-eyes on, non-admin worker with a `worklog:read,worklog:write` key. enter + confirm + approve -> 403; `PUT entries/{id}
{boardId:0}` -> 200; confirm + approve(billable, rate) -> 200, `clientTenantId` still set, `fourEyesUpheld=false`. One person
can still bill client time to themselves with the switch on, which is the ticket's whole problem statement.

Not a bug in the PR's reading of the ticket: "no board = nothing to enforce" was explicit. The hole is *moving an entry off*
a four-eyes board, not entries that never had one. The verdict stays honest (not upheld) and the edit is in the audit trail,
so this is detectable after the fact, but the control did not enforce.

Suggested fix handed to the implementer: in `UpdateEntry`, remember the board before the attribution block; if it changed
AND the caller `IsPreparer` AND the old board has the switch on AND the new board (or none) does not -> 403
`four_eyes_required`. Non-preparers can still re-attribute. Same family as the human admin being able to flip the switch off
and on again: by design (admins own the control), so the control is separation of duties, not tamper-proofing.

## Pattern (review checklist item)
A separation-of-duties gate that reads an attribute of the guarded record (board, owner, category) is only as strong as the
set of people who can edit that attribute. For every such gate, probe "change the attribute through the ordinary edit
endpoint, then do the gated action" as the constrained actor. Sibling of
`review-gate-configuration-write-path-unprotected-taskmanager-task2` (there the gate's *configuration* was writable by
the constrained actor; here its *input* is). The PR's own 18 tests could not catch it: each exercises the gate on a
fixed attribution.

## Verification techniques that worked (cheap, reusable)
- **Genuine legacy-schema DB without an old checkout build**: `git worktree add --detach <path> origin/develop`, build, boot the
  develop `TaskManager.Api.dll` once with `ConnectionStrings__Default=Data Source=<scratch>.db` and `ASPNETCORE_URLS` on a spare
  port (PowerShell `Start-Process -PassThru` gives the Windows PID to kill; capture it, never kill by image name). Then seed
  legacy rows with python `sqlite3` (the DB is in WAL mode; read/write through sqlite so the `-wal` is honoured, then
  `pragma wal_checkpoint(TRUNCATE)` and copy the single file) and boot the PR head against the copy. The ~65 `fail:` EF log lines
  on that second boot are the expected duplicate-column catches of `TryExec` for columns develop already added, not errors.
- **"Same N failures as clean develop" is a claim**: run exactly those tests on the baseline worktree (4/4 failed there) and,
  for vitest, `AppSidebar` there too (33 failed / 15 passed on both).
- **node_modules junction for a baseline worktree**: `cmd /c mklink /J <base>\frontend\node_modules <pr>\frontend\node_modules`,
  and BEFORE `git worktree remove --force` delete the junction with `cmd /c rmdir <junction>` (removes the link only), then
  confirm the real node_modules still has its contents.
- A reviewer cannot request changes on a PR authored by the same GitHub account (the agent account opens and reviews);
  post the review as a PR comment instead.

Related: `taskmanager-worklog-four-eyes-4687-refined-after-decision-only-admins-see-others-entries-split-loses-confirmer`,
`review-gate-configuration-write-path-unprotected-taskmanager-task2`, `taskmanager-selfheal-ordering-incident-1434`.
