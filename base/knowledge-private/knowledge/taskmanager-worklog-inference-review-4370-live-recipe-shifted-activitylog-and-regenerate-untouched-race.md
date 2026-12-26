---
title: TaskManager Worklog inference review (4370, PR #273) - simulate a workday by shifting ActivityLogs on a scratch DB, and the confirm-vs-re-run race in "regenerate untouched rows" jobs
source: JengoWork task 4370 review of <github-org>/taskmanager PR #273, 2026-10-03
type: pattern
date_integrated: 2026-10-03
tags: [taskmanager, worklog, inference, review, live-verification, concurrency, scratch-db, idempotent-rerun]
relevance_to_jengo: Extends the 4773 scratch-instance recipe with the one trick needed to verify any time-based feature (real log rows, controlled timestamps) and names a generic review check for jobs that delete-and-recreate machine-made rows next to human-touched ones.
---

# Reviewing a time-based inference feature live, and the race hiding in "regenerate the untouched rows"

## Core claims
1. Real activity can not be made to look like a workday through the API: `ActivityLog.CreatedUtc` is `DateTime.UtcNow`, so every seeded event lands within seconds of each other. To verify clustering, gaps and thresholds live, create the rows through the real API (so the log writer, board-access and DTO paths are genuine), then rewrite only `ActivityLogs.CreatedUtc` on the **scratch** SQLite DB with `sqlite3` (`update ActivityLogs set CreatedUtc=? where Id=?`) to a controlled morning / afternoon / lone-evening pattern. Late evidence is simulated the same way with a raw `insert into ActivityLogs`.
2. Falsifiable live scenario for any "re-runnable suggestion" engine, in this order: dry run, run, identical re-run (must report 0 superseded), per-run threshold override (untouched rows superseded, nothing else), then confirm one row, **PUT**-edit one (the entry edit route is `PUT /api/worklog/entries/{id}`, PATCH returns 405), reject one, add late evidence inside each, re-run, and read back every row. Expect: confirmed stays confirmed, edited keeps the human text and the new suggestion only fills the remainder, rejected is never proposed again, nothing is billable.
3. A job that reloads "untouched machine rows" and marks leftovers superseded (`WorklogInferenceController.RunLockedAsync`) classifies the rows BEFORE its transaction and the entity has no concurrency token, so a human Confirm that commits between the load and the save leaves a **confirmed row flagged superseded** (EF only writes the changed columns, so nothing detects it). Window is milliseconds and the run is user-triggered, so it was a non-blocking note, but it is the generic shape of every "regenerate untouched" job.

## Review check (generic)
For any job that deletes or supersedes machine-made rows while humans can act on the same rows: where is the "is it still untouched" decision made relative to the write? Either re-check the state inside the transaction (`WHERE ApprovalState='suggested' AND NOT edited`) or add a concurrency token. Also confirm that every human mutation path writes the audit action the "touched" test reads (here Edited, Split, Merged, Transition: verified closed set in `WorklogAuditActions`).

## Smaller things found on the way
- Merge of `develop` into a long-lived worklog PR conflicts mechanically in `AppDbContext.cs`, `frontend/src/api.ts` and `WorklogView.tsx` (each worklog task adds a block in the same places); diff3 markers with an empty base block, keep both sides.
- A lead-in extended before the window start, and a leave day returning no schedule windows, are the two engine edge cases not covered by tests (both cosmetic).
- Console 403s on the Worklog page for a non-admin dev user are `/api/approvals` and `/api/tenants`, pre-existing, not feature noise: capture `response` events (status, url) before blaming the PR.
- Evidence connectors (Git / Meet / calendar) were deferred with "separate work" and no ticket: scanned all 241 tasks of board 3 by name, none existed, filed 4824.

## Connections
[[taskmanager-review-live-verification-recipe-scratch-instance-dev-login-playwright-4773]] (base recipe: PID, dev login, Playwright env), [[taskmanager-resumed-wip-pr-head-has-crlf-working-tree-lf-grep-cr-false-negative-4376]] (same worklog family).
