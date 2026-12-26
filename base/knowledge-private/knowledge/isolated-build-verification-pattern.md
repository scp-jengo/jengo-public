---
title: Isolated build verification when the .sln is environmentally broken
source: Self-observation during ClickUp task 869d7xu1b — Step 6 TopicalDriftService (2026-05-10)
type: pattern
date_integrated: 2026-05-10
tags: [build-verification, dotnet, orchestration, false-blocker, environment-mismatch]
relevance_to_jengo: When local `dotnet build SEOGod.sln` fails because of a transitive framework version mismatch (here: SEOGod=net9.0 but sibling Hazina=net10.0), every PR appears to fail equally. Without a verification path the agent either ships blind or stalls. The isolated-build pattern lets the agent prove the diff itself is clean before pushing.
---

# Isolated build verification when the .sln is environmentally broken

## Core claim

When the full-solution build fails for reasons that are **inherited base-branch debt** (not caused by the current diff), the agent can still prove its own changes compile and pass tests by spinning up a temporary throwaway project that:

1. Targets the framework the real project targets (e.g. `net9.0`).
2. Pulls the new files via `cp`.
3. Adds **stubs** for any types the new files reference (entities, DbContext) without dragging in the broken transitive deps.
4. Pulls only the package deps the new code actually needs (EF Core, Logging.Abstractions, Options, Configuration.Abstractions).

If the new code compiles and the new tests pass in this isolated build, the diff is clean. The CI failure that ships with the PR is base-branch debt and should be flagged as such in the PR body.

## Mechanism

The Step 6 session encountered:

```text
SEOGod.Core.csproj : error NU1201: Project Hazina.Auth.Core is not compatible with net9.0.
  Project Hazina.Auth.Core supports: net10.0
```

`develop`, Step 3 PR #490, and Step 7 PR #487 all hit the same error — the local Hazina checkout was upgraded to net10 while SEOGod stayed on net9. CI on every Step PR shows `parallel-tests FAILURE` for the same reason.

Naïvely, this means the agent cannot verify any code locally. But the new files only depend on:

- `Microsoft.EntityFrameworkCore` (and `.InMemory` for tests)
- `Microsoft.Extensions.Options`
- `Microsoft.Extensions.Logging.Abstractions`
- `Microsoft.Extensions.Configuration.Abstractions`
- `Microsoft.Extensions.Hosting.Abstractions`
- `Microsoft.Extensions.DependencyInjection.Abstractions`

None of those touch Hazina. So an isolated project that imports just these packages, copies the new `.cs` files, and stubs the entities the new code references (Website / Page / BlogPost / SEOGodDbContext) builds clean and runs tests green. That is sufficient evidence the diff is correct.

## Recipe

```bash
# 1. Compile-only verification
mkdir _isobuild && cd _isobuild
dotnet new classlib --framework net9.0 --force
rm Class1.cs
cp ../path/to/new/files/*.cs .
# Write a _isobuild.csproj with just the abstractions packages.
# Write a _Stubs.cs with the minimum entity / DbContext shapes the new code references.
dotnet build -c Debug    # → 0 errors = diff compiles

# 2. Test verification
mkdir _isotests && cd _isotests
dotnet new xunit --framework net9.0 --force
rm UnitTest1.cs
cp ../path/to/test/file.cs .
cp ../_isobuild/*.cs .
# Add InMemory + xunit + FluentAssertions to the csproj.
# Make sure _Stubs.cs OnModelCreating configures any non-conventional keys
# (e.g. WebsiteEmbeddingCentroid uses WebsiteId as PK, not Id).
dotnet test    # → all green = behaviour verified
```

## Stub trap — non-conventional EF keys

First test run failed with 12/15 errors because the stub `SEOGodDbContext` had no `OnModelCreating`. EF Core can infer keys for entities with an `Id` property, but `WebsiteEmbeddingCentroid` uses `WebsiteId` as the PK. Without explicit `HasKey(e => e.WebsiteId)`, the InMemory provider throws on `Set<WebsiteEmbeddingCentroid>()`.

Lesson: when stubbing a DbContext, mirror the **real** entity-config calls for any non-conventional key. Compositions, alternate keys, and unique indexes that gate behavior must be in the stub too.

## Cleanup trap

The `_isotests` folder retained file handles after `dotnet test` completed. `rm -rf _isotests` from bash returned `Device or resource busy`. `Remove-Item -Recurse -Force` from PowerShell returned `True` for `Test-Path` after running. Only `cmd /c "rmdir /S /Q ..."` actually removed the directory. **On Windows, after running .NET test processes, prefer `cmd /c rmdir /S /Q` over bash `rm -rf` for cleanup.**

## When to use this

- Local `dotnet build` of the .sln fails for a reason that's **not your diff** (transitive package mismatch, missing tooling, broken sibling repo).
- Sister PRs on the same base branch have identical CI failures.
- You need to verify your diff before pushing, and waiting for CI is wasteful when the base CI is known-broken.

## When NOT to use this

- The build failure IS in files you wrote — fix the real build, don't sandbox around it.
- The base-branch CI is green for sister PRs but red for yours — your diff is the cause.
- The verification you need is integration with the broken layer itself (e.g. you're testing the Hazina interaction).

## Connections to existing knowledge

- `working-tree-residue-corrupts-pr-build.md` — opposite failure mode: working-tree noise makes a clean PR look broken. Same family: **trust the verification, but verify the verification.**
- `tester-failure-report-build-break.md` — for distinguishing diff-caused from environment-caused breaks.

## Actionable takeaways for Jengo

1. When the .sln build fails, before declaring the PR blocked, check sister PRs on the same base. If they all fail identically → it's environment debt → run isolated build to verify the diff.
2. Document the inherited debt explicitly in the PR body so the reviewer doesn't waste time chasing it.
3. Keep stubs minimal but mirror non-conventional EF Fluent API config or the InMemory provider will lie.
4. On Windows, .NET test runs leave file handles. Use `cmd /c rmdir /S /Q` for cleanup, not bash `rm -rf`.

## Refinement (2026-08-11, task 211, seo-god worktree cleanup) — `cmd /c rmdir` is not a guaranteed fix on this shared host

The `cmd /c rmdir /S /Q` workaround above assumes the locking handle is your own now-exited process. On this orchestration host, `cmd /c rmdir` can *still* fail — with a more specific error than bash's generic "Device or resource busy": `The process cannot access the file because it is being used by another process.` That phrasing means a **different, currently-running** process holds the handle — very plausibly a concurrent sibling orchestration session with its own worktree/build/watcher touching an overlapping path, or host-level AV/indexing. Confirmed on `C:/projects/seo-god-211/frontend` immediately after a `git worktree remove` (which itself failed with `Invalid argument`, but did successfully unregister the path from `git worktree list` / survives `git worktree prune`) and a completed `npx vitest run` + `npm run build` — no process of mine should still have had it open.

**Actionable refinement:** when `cmd /c rmdir /S /Q` fails with "used by another process" (not the plain bash "busy"), do NOT retry-loop, and do NOT hunt down and kill the owning PID by image name — this host runs many concurrent orchestration sessions' own `node.exe`/`dotnet.exe` processes, and Rule about never killing by image name applies here just as much as to a deliberately-started dev server. Leave the directory in place (it costs disk, nothing else), `git worktree prune` to unregister it from git's own bookkeeping so a new worktree isn't blocked, and note it in the worktree pool registry as "orphaned, safe to delete manually once free" for a later housekeeping pass rather than trying harder in the moment.
