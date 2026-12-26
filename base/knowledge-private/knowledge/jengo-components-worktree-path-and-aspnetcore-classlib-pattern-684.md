---
title: git -C worktree-add relative-path resolution + minimal ASP.NET Core class-library SDK pattern
source: JengoWork task 684 (jengo-components, Extract BasicAuthMiddleware to dotnet/auth)
type: pattern
date_integrated: 2026-08-26
tags: [git-worktree, dotnet, aspnetcore, jengo-components, extraction-cluster]
relevance_to_jengo: two reusable, non-obvious gotchas for every future jengo-components dotnet/* extraction task
---

# git -C worktree-add relative-path resolution + minimal ASP.NET Core class-library SDK pattern

## Core Claims

1. `git -C <repo> worktree add -b <branch> <relative-path> <start-point>` resolves `<relative-path>`
   against `<repo>` (the `-C` target), not against the shell's own cwd — even when the shell was
   just `cd`'d to the intended parent directory first.
2. A .NET class library that needs plain ASP.NET Core types (`RequestDelegate`, `HttpContext`,
   `IConfiguration`) without being a hosted web app itself must use `Sdk="Microsoft.NET.Sdk"` (not
   `Microsoft.NET.Sdk.Web`) + an explicit `<FrameworkReference Include="Microsoft.AspNetCore.App" />`
   + explicit `using Microsoft.AspNetCore.Http;` / `using Microsoft.Extensions.Configuration;` in the
   .cs file — `Microsoft.NET.Sdk.Web`'s implicit-usings convenience is what silently makes the
   original in-app copy compile without those usings, and `Sdk.Web` itself defaults `OutputType` to
   `Exe`, which then fails a library-only build with `CS5001: no Main method`.
3. jengo-components (<github-org>/jengo-components) has no single canonical base clone at a predictable
   path — the working "pool" is several sibling per-task worktrees, and whichever one happens to
   exist already becomes the de facto hub for `git worktree add`/`worktree list` (confirmed:
   `<jengo-root>-components-679` held the worktree list; `<jengo-root>-components-684`,
   `-681`, `-724` were linked from it; `-685` existed as an entirely separate, unlinked clone).

## Key Concepts

- **`-C <dir>`** changes git's *working directory for the whole command*, including how it resolves
  any relative pathspec argument later in the same command line — not just which repo's refs it
  reads.
- **`Microsoft.NET.Sdk` vs `Microsoft.NET.Sdk.Web`** — `Sdk.Web` is the ASP.NET Core *application*
  SDK: it implies `OutputType=Exe`, pulls in static-web-assets tooling, and turns on implicit global
  usings for ASP.NET Core namespaces. `Sdk` (plain) is the general-purpose SDK used for real class
  libraries; it has none of that, so any ASP.NET Core type needs an explicit `FrameworkReference` and
  an explicit `using`.

## Architecture / Mechanism

Failure sequence observed this session:
```
cd /c/projects
git -C jengo-components-679 worktree add -b feat/684-x jengo-components-684 origin/main
```
This created the worktree at `/c/projects/jengo-components-679/jengo-components-684` — nested
*inside* the 679 worktree — not at `/c/projects/jengo-components-684` as intended, because `-C
jengo-components-679` made git treat `jengo-components-684` as relative to that directory. Files
written to `/c/projects/jengo-components-684/...` before this was caught landed in a plain
non-git directory (no `.git` at all), silently accumulating outside version control until the next
git command (`git status`) errored with "not a git repository" and exposed the mistake.

Fix applied: salvage the files to a scratch temp dir, `git worktree remove --force` the
wrongly-nested worktree, delete the stray non-git directory, re-run `git worktree add` with an
**absolute** target path (`/c/projects/jengo-components-684`, no `-C` needed since a plain path
works from any cwd), then copy the salvaged files back in.

ASP.NET Core class-library failure sequence:
```
Sdk="Microsoft.NET.Sdk" + FrameworkReference only        -> CS0246 (RequestDelegate/HttpContext/IConfiguration not found — namespaces never imported)
Sdk="Microsoft.NET.Sdk.Web" + FrameworkReference          -> CS5001 (no Main — Sdk.Web defaults to an exe)
Sdk="Microsoft.NET.Sdk" + FrameworkReference + explicit usings -> builds clean, 0 warnings
```

## Implications for Jengo

- Whenever `git worktree add` needs a path that must land in a specific parent directory (not the
  `-C`'d repo's own directory), always pass an **absolute** path as the worktree target, never a bare
  relative name — this removes the ambiguity entirely regardless of which repo `-C` points at.
- Before trusting any newly-created worktree's file writes, run `git status --short` (or equivalent)
  once immediately after the `git worktree add` call returns, confirming the path it printed matches
  the intended absolute path — catches this class of mistake at the cheapest possible point, before
  any file content is written.
- For any future `dotnet/*` extraction in the jengo-components cluster whose source file is
  middleware/filter/handler code (constructor taking `RequestDelegate`, `HttpContext`,
  `IActionFilter`, etc.) — not just this task's `BasicAuthMiddleware` — apply the
  `Microsoft.NET.Sdk` + explicit `FrameworkReference` + explicit `using` pattern directly; don't
  rediscover it by trial and error. Likely future hits in the same cluster per COMPONENTS.md:
  CSRF Double-Submit Cookie Middleware, API Key Authentication Middleware, SsrfGuard/SecurityHeaders
  (task 716), RBAC middleware (task 719).
- Don't assume jengo-components has one stable base-repo path the way most other project repos do —
  check `git worktree list` from whichever sibling worktree is found first (or any known worktree),
  and if none exist yet, clone fresh rather than guessing a canonical path.

## Connections to Existing Knowledge

- [[jengo-components-basicauthmiddleware-684-refined]] — the refinement memory for this exact task
- `jengo-knowledge-private/knowledge/jengo-components-extraction-cluster-hard-predecessor-676.md` —
  cluster-wide context (stale `E:\` path convention, per-sibling coupling notes)
- Distinct from the repeated "edited base repo directly, no worktree at all" mistake logged
  elsewhere (869egbcc1, JengoWork task 211, 869ej11zv, 869ehd33b) — this is a *worktree was
  correctly intended and a `git worktree add` call was made*, but its relative-path argument
  resolved against the wrong directory, landing inside another already-existing worktree instead
  of a bare non-worktree location.

## Actionable Takeaways

- Always pass an absolute path to `git worktree add` when combined with `-C` (or any cwd differing
  from the intended parent), never a relative one.
- Default new jengo-components ASP.NET-Core-typed class libraries to: `Microsoft.NET.Sdk` +
  `<FrameworkReference Include="Microsoft.AspNetCore.App" />` + explicit
  `using Microsoft.AspNetCore.Http;` (and `Microsoft.Extensions.Configuration;` if reading
  `IConfiguration`) at the top of the copied file.
