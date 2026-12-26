# TaskManager worklog four-eyes (4687): PR #278 round 2 approved and merged, and the review recipe that proved it

**Confirmed:** 2026-10-05, task 4687, PR #278 (<github-org>/taskmanager), squash `2d0020b` into develop. Companion to
[[taskmanager-worklog-four-eyes-4687-implemented-preparers-snapshot-verdict-from-actual-approver-legacy-boot-proof]]
(implementer side) and [[taskmanager-worklog-four-eyes-4687-refined-after-decision-only-admins-see-others-entries-split-loses-confirmer]].

## What the review had to prove (and how)

A "separation of duties at one endpoint" feature is only as strong as the set of OTHER routes that can reach the
protected state or move the key the gate reads. Enumerated, not assumed:

1. **Writers of the protected state.** `grep "ApprovalState ="` + `grep "new TimeEntry"` + `grep "UPDATE TimeEntries|ExecuteUpdate"`:
   exactly one assignment can produce `approved` (`WorklogController.Transition`); the five creators start at
   draft/suggested; split and merge refuse approved sources. This is the structural fact the ticket's "How to review"
   asks for.
2. **Writers of the gating key.** The gate is keyed on `TimeEntry.BoardId`. That column is only written by
   `UpdateEntry` (via `ApplyWorkItemAsync` / the explicit clear) and at creation. Moving the *task* to another board
   (`POST /api/items/{id}/move-board`) does NOT touch time entries (they denormalize the board), so it cannot sidestep
   the gate - proven live (entry stays on the four-eyes board, approve still 403). Re-pointing the entry's
   `WorkItemId` to a task on a no-switch board derives a new BoardId and is caught by the same round-1 guard.
3. **Legacy schema.** Booted develop (git-archived into a scratch dir, not a worktree) on a scratch SQLite file to get a
   genuinely old-schema DB, seeded legacy approved + agent-confirmed entries through its API, copied the DB, booted the PR
   head against the copy: new ALTERs ran, only the expected duplicate-column `TryExec` catches failed (65 of them - do
   not mistake those `fail: ...Command[20102]` log lines for a problem), backfill restored approvers/confirmers/split
   parts from the audit trail.

## Reusable recipe pieces (new)

- **Serve a scratch Vite build without touching the worktree:** `npx vite build --outDir C:/temp/<x>-www --emptyOutDir`,
  then start the API with env `ASPNETCORE_WEBROOT=C:/temp/<x>-www` (plus `ASPNETCORE_ENVIRONMENT=Development`,
  `ConnectionStrings__Default=Data Source=...`, `ASPNETCORE_URLS=http://<ip-address>:<port>`). No copy into
  `TaskManager.Api/wwwroot`, nothing to clean in the repo.
- **Admin UI session without IAM:** the dev cookie user is never admin (roles come from claims, editing `Users.IamRoles`
  in SQLite changes nothing - see [[taskmanager-local-dev-bypass-auth-playwright-verification]]). Instead seed `Users` +
  `ApiKeys` rows (SHA256 upper-hex of the `tm_...` token; `Users.IamRoles`, `ProvisionedFromIam`, `IsActive`, `Language`
  are NOT NULL) and give Playwright `extra_http_headers={"Authorization": token}`. Side effects of the forced header: Google-font CORS errors and 403s on
  `/api/approvals` are harness noise, not product bugs.
- **Playwright `locator.uncheck()/check()` false failure:** "Clicking the checkbox did not change its state" on a
  controlled checkbox whose state flips only after an async server round-trip (BoardAccess four-eyes switch). The click
  DID land. Use `click()`, wait, then read the server value.
- **Windows junction hygiene:** to run a develop copy's vitest with the real `node_modules`, make a junction
  (`cmd /c mklink /J`) and remove it with `cmd /c rmdir <junction>` BEFORE any recursive delete of the parent.
  `rm -rf` through a junction can delete the target's contents.
- **Task detail route:** `/api/tasks/{id}` (not `/api/items/{id}`, which is PUT/DELETE-only and returns the SPA shell on GET).

## Baseline worth knowing

`AppSidebar` vitest on pristine develop (33edfd8): **33 failed / 15 passed**, all "Unable to find an element with the
title: Board actions / Folder actions / New folder / Create board" (the sidebar now hides those behind a collapsible
project group, #277). Identical on PR heads that touch `AppSidebar.tsx` by a prop - do not spend a review cycle
re-diagnosing it; compare counts against develop instead.

## Design notes left in the PR (non-blocking)

- Merging human time makes the merging user a preparer (merge row's created-by); with two human admins, B merging A's
  entries leaves nobody able to approve the result.
- An audit row on toggling the board switch would be the natural follow-up.
- Backfill's correlated `mergedFrom` subquery re-runs on every boot for every human entry without a snapshot (indexed on
  `TimeEntryId`, cheap today).
