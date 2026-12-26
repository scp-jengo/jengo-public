---
title: TaskManager already has an ActivityLog table covering every mutation — check it before building new per-task history tracking
task: JengoWork task 477 (taskmanager), PR #8
date: 2026-08-22
---

## What happened

Task 477 asked for the task detail view's "Comments" section to become three tabs:
Comments / History (full status-change audit trail) / Active (just the latest entry).

Before writing any tracking code, a `gh pr list --search "history"` / `--search "audit"`
sweep (per the TOPIC-KEYWORD FALLBACK step) surfaced PR #7 — task 546's "Team-activity
analytics" work, merged three days earlier. It added an `ActivityLog` table
(`TaskManager.Api/Models/Entities.cs`) with a row per mutation: `WorkItemId`, `Action`
(`created`/`moved`/`commented`/`edited`/`assigned`/`unassigned`/`attachment`/`deleted`),
`FromLane`/`ToLane`, `Detail`, `UserId`, `CreatedUtc` — written via a single
`ActivityLogger.Log(...)` call from every mutation endpoint (`WorkItemsController`,
`AttachmentsController`, `ClickUpV2Controller`'s status-PUT path). It already existed
purely to power an org-wide analytics dashboard (`AnalyticsController` — summary/
member/timeseries), filterable by user and category, but had **no per-task read path**.

So task 477 needed zero new tracking: just one new endpoint,
`GET /api/items/{id}/activity`, filtering the existing table by `WorkItemId` instead of
`UserId`/category, plus the frontend tab UI. Every status change already had a row waiting
— the "History" tab's data existed the moment task 546 shipped.

## Principle

Before building new mutation-tracking/audit-log infrastructure for a "show me the history
of X" request, search for an existing activity/audit table first — a broad org-level
analytics or audit feature often already logs the exact events a narrower, later
per-entity view needs; the gap is usually only a missing filtered read endpoint, not the
tracking itself. The general form of this check: `gh pr list --search <topic-noun>` across
a handful of synonyms (here: "history", "audit", "tab") before assuming a feature needs
ground-up tracking, per the existing TOPIC-KEYWORD FALLBACK protocol step — this is a
concrete example of that step paying off by avoiding duplicate tracking, not just avoiding
a duplicate PR.

## Implication for Jengo

When a task's own acceptance criteria include "show history/audit trail for X" and the
repo has any prior audit/analytics/activity-log work (dashboard, reporting, compliance
feature), grep for its underlying table/model FIRST. A ~20-line read endpoint reusing
existing data is a much smaller, safer PR than parallel tracking that can drift out of
sync with the original.

See [[jengoagi-backup-config-history-869e8dgq6-pr101-review]] for a similar
already-exists-just-needed-a-read-path pattern in a different repo.
