---
title: TaskManager RepoWatch is already per-board; GitHub panel scoping gap is only the missing owner/repo slug
task: 3680
project: TaskManager
date: 2026-09-18
---

## What was assumed vs. what's actually true

Task 3680's own bug report claimed `RepoWatch` "only has a `LocalPath` field - no owner/repo GitHub slug" and implied it has no board association at all, framing the per-board wiring as still-to-build. Reading the live code (`TaskManager.Api/Models/Entities.cs:523`, `origin/main`) shows `RepoWatch` is already per-board today: `BoardId` is a NOT NULL FK to `Board` with a cascade delete and an index, served via `RepoWatchesController.cs` (`api/boards/{boardId}/repo-watches`). The real gap is narrower than the report assumed: RepoWatch has no GitHub owner/repo slug field, because it was built for an unrelated feature (`GitChurnService`/`RepoWatchBackgroundService` auto-creating "Refactor pass" tasks after N commits from `LocalPath`, `CommitThreshold`), not for the GitHub branch/PR panel.

## The actual bug

`GitHubController.cs` (route `api/items/{itemId:int}/github`) reads `GitHub:Token`/`GitHub:Owner`/`GitHub:Repo` as flat global `IConfiguration` keys (`appsettings.json:39-43`) with zero per-board lookup — every task on every board searches the same one repo. Fix is to extend `RepoWatch` with an optional owner/repo field and have `GitHubController` resolve it from the calling task's board's `RepoWatch` row, falling back to `Configured=false` (an existing, already-implemented "not configured" state in `GitHubPanel.tsx`) when no row/no repo is set. `GitHub:Token` stays global since one PAT can read multiple repos in the org.

## Reusable precedent found in the same investigation

- Test pattern for this controller family: `RepoWatchApiTests.cs` / `GitHubApiTests.cs` in `TaskManager.Api.Tests` — `WebApplicationFactory<Program>` + throwaway SQLite, sometimes a bespoke factory injecting a real local `HttpListener` test endpoint instead of mocking `HttpClient` (`GitHubTestFactory`, on an unmerged branch).
- No `RepoWatch` row exists for ANY board today — the table is created empty via raw DDL in `Program.cs` (`IF NOT EXISTS`), no seed data anywhere in the repo. A schema change here must be an additive, nullable `ALTER TABLE`.
- Task 1732's own follow-up (ahead/behind compare + Create-PR button, branch `feature/1732-github-ahead-behind-create-pr`) is NOT merged to `origin/main` yet — build anything touching `GitHubController` against the simpler, currently-merged version, not that branch.

## Principle

Before drafting a refined spec around a backlog task's own stated architecture gap, verify the gap against the live code rather than the ticket's prose — a ticket can correctly identify the SYMPTOM (wrong repo shown) while misdiagnosing the CAUSE (claiming a field is missing board association when it already has one), and building around the wrong diagnosis risks a bigger-than-necessary redesign (a new entity) instead of the minimal correct fix (extend the existing one).

## Connections
- taskmanager-clickupv2-tenant-scoping-3581-3606.md (same repo, same "verify the live code before trusting a stated gap" pattern)
