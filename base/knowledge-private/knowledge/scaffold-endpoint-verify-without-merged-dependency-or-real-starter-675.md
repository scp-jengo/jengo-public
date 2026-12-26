---
title: Verifying a "shell out + register-on-success-only" endpoint before its real dependencies exist (task 675 implementation)
date: 2026-08-26
category: verification-technique
status: active
---

## What happened

Implementing task 675 (`POST /api/projects/scaffold` on jengo-agi — runs jengo-components'
`scaffold.ps1`, registers the result via `ProjectConfigurationService.AddProject` +
`PROJECT_MASTER_MAP.md`, but only on real success). Two of the endpoint's real dependencies did
not exist yet at implementation time: task 676 (registers `jengo-components` under a synthetic
`ListId` in `project-configuration.json`) was still an open, unmerged PR, and
`jengo-components/starters/` has no starter directories at all yet (confirmed via
`gh api repos/<github-org>/jengo-components/contents/starters` → 404). Neither gap should block a
real, live, machine-checked verification of the endpoint itself.

## The technique

1. **Adopt an existing local checkout instead of waiting for the registering PR to merge.**
   `RepoCheckoutService.EnsureCheckoutAsync(listId)` doesn't care whether the project is
   `Enabled` — it only needs `GetProject(listId)` to return something with either a valid
   `LocalFolderPath` (adopted as-is if the directory exists) or a `GitHubRepoUrl` (cloned). A
   stray task worktree for an unrelated jengo-components task (e.g. `jengo-components-679`,
   already checked out on this host for a different ClickUp task) is a perfectly real git repo
   containing the real `scaffold.ps1` — register it live via the existing
   `POST /api/projects {"listId":"jengo-components","name":"jengo-components","localFolderPath":"C:\\...\\jengo-components-679"}`
   call, and the checkout step resolves immediately with zero cloning and zero dependency on
   task 676's PR having merged.
2. **Prove the "no starter yet" failure path is the SAME real error the live system will show
   today**, not a synthetic stand-in — call the endpoint with a real supported `type` and let
   `scaffold.ps1` itself fail with its own `Write-Error "Starter '$Type' not found..."`; capture
   that this surfaces cleanly through the HTTP response with nothing registered. This is exactly
   what the task's own "How to test" section asked for.
3. **Prove the full success path without waiting for a real starter to land upstream** — create a
   throwaway starter folder directly inside the adopted local checkout
   (`<checkout>/starters/<type>/package.json` + a placeholder file), scaffold against it, then
   delete the folder afterward. This is local-only scratch content in someone else's task
   worktree, never committed — safe because nothing there is tracked by this task's own branch.
4. **Test a shared-file append (`PROJECT_MASTER_MAP.md`) without touching the real shared
   file** — the endpoint's target path is configurable
   (`Projects:MasterMapPath`/`Projects__MasterMapPath` env var); point it at a scratch copy of
   the real file for the test run, then diff the scratch copy's tail against expectations. The
   real, shared, multi-writer `jengo-registry-machine` file is never opened for writing during
   verification.
5. **jengo-agi does not respect `ASPNETCORE_URLS`** — see
   [[jengo-agi-local-verify-server-port-not-aspnetcore-urls]]; use `Server__Port` instead, or the
   locally-run instance fails to bind (or silently binds the real deployed port and conflicts).

## Why this generalizes

The shape — "new endpoint whose Definition of Done cites an upstream registration task that
hasn't merged yet, plus a resource (starter/template/config) that doesn't exist yet either" — is
common for scaffolding/bootstrapping features layered on top of an in-progress extraction
project (see [[jengo-components-extraction-cluster-hard-predecessor-676]], a 14+ task cluster).
The general move: adopt any structurally-equivalent real local state that already exists on the
host (a stray worktree, an existing DB row, an existing file) to exercise the real code path live,
rather than either (a) blocking on the missing dependency merging, or (b) mocking the dependency
away and only proving the mock was self-consistent.

## Connections

- [[jengo-components-scaffold-endpoint-project-new-ps1-broken-675]] — the refinement-phase
  design doc for this same task; covers *why* the endpoint reuses `RepoCheckoutService` +
  `POST /api/projects`'s registration call instead of chaining to `project-new.ps1`. This doc
  covers *how the resulting implementation was verified* before either real dependency existed.
- [[jengo-agi-local-verify-server-port-not-aspnetcore-urls]] — the port-binding gotcha hit while
  standing up the local instance for this verification.
- [[jengo-agi-isolated-harness-verify-without-booting-live-orchestrator]] — a stronger-isolation
  sibling pattern (throwaway Kestrel harness, never touching the real orchestrator process at
  all) for cases where even a second full jengo-agi instance on a different port is too risky
  (duplicate ClickUp dispatch); this task's local run was safe to do directly since scaffold
  registration doesn't touch dispatch/polling logic.
