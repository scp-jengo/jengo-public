---
title: jengo-agi's project-configuration.json was never tracked in git; live prod copy has drifted independently
source: task 676 (JengoWork board 1), PR #114
type: discovery
date_integrated: 2026-08-26
tags: [jengo-agi, config-drift, git-tracking, deploy, runtime-state]
relevance_to_jengo: any future task asking to "edit project-configuration.json via a normal worktree/PR workflow" will silently fail to affect the live Projects dashboard unless this drift is understood
---

# jengo-agi's project-configuration.json was never tracked in git; live prod copy has drifted independently

## Core Claims

1. `<jengo-root>-agi\project-configuration.json` (the dev-checkout copy) has never been committed to git, in any branch — confirmed via `git show origin/develop:project-configuration.json` failing with "exists on disk, but not in 'origin/develop'".
2. `scripts/self-deploy-helper.ps1`'s own comments assume the opposite: "the repo commits copies of runtime config files (configuration.json, project-configuration.json, ...)" — describing intended architecture that was never actually realized in practice.
3. The file is loaded/saved at runtime from `AppDomain.CurrentDomain.BaseDirectory` (`ProjectConfigurationService.cs`), i.e. wherever the running binary sits — NOT from any fixed repo path. Multiple independent copies exist: the dev-checkout root, each `bin/Debug`/`bin/Release` output folder, and the real production deploy target `C:\deployed\jengo-agi\`.
4. The production copy at `C:\deployed\jengo-agi\project-configuration.json` has drifted far ahead of the dev-checkout copy — 26 entries with a rich schema (`VersionTrackingType`, `DbType`, `HealthCheckUrl`, `VersionGapTaskId`, etc., all actively written by the running app's own poll/version-check cycles) vs. 18 minimal entries in the dev copy.
5. `self-deploy-helper.ps1` deliberately excludes `project-configuration.json` from being overwritten during deploy (its `$runtimeOwned` array, with an explicit comment: "without /XF robocopy replaces the live runtime state with stale repo versions on every deploy (observed 2026-07-22: board curation and maxConcurrent silently reset)"). This is correct, deliberate design — but it also means a git-tracked change to this file will never propagate to a live deploy target that already has its own copy.

## Key Concepts

- **Runtime-owned config file**: a JSON file the app both reads AND continuously writes (unlike source code or static config), structurally closer to a lightweight database than to version-controlled source. `configuration.json`, `project-configuration.json`, `task-cooldowns.json`, `orchestrator-state.json`, etc. are all in this category for jengo-agi.
- **Additive-copy-with-exclusion deploy**: `self-deploy-helper.ps1` copies build output to the deploy target additively (no mirror/purge) and explicitly excludes the runtime-owned file list from being touched at all — so a fresh deploy target gets the repo's seed copy (if committed), but an existing deploy target's live file is never clobbered by a redeploy.

## Architecture / Mechanism

For a **fresh** deploy target with no existing `project-configuration.json`, a git-tracked copy in the repo would seed the initial state. For an **existing** deploy target (the only one that currently exists — `C:\deployed\jengo-agi\`), the live file is permanently decoupled from git once created; deploys never sync it in either direction.

## Implications for Jengo

Any ClickUp/JengoWork task phrased as "add an entry to project-configuration.json via a PR, then check the Projects dashboard" has a structurally unmeetable manual-test step: merging the PR updates the git-tracked dev-checkout copy only. The live dashboard reads `C:\deployed\jengo-agi\project-configuration.json`, which the deploy script will never touch on subsequent deploys. Making an entry appear live requires either:
- Directly editing the live file (same class of edit the app's own Projects UI already permits at runtime for fields like `GitHubRepoUrl`/`Description`/`Enabled`) — carries a real, if small, risk of racing the running app's own read-modify-write cycle, so do this carefully (fast read → append → validate → write) and only for pure ADDITIVE, low-risk entries (e.g. `Enabled: false`);
- or waiting for a fresh deploy target where no live copy exists yet.

Do not assume "PR merged" == "visible in the live JengoAGI Projects dashboard" for this file. State this gap explicitly in the ClickUp comment/PR body rather than implying the manual dashboard check passed.

## Connections to Existing Knowledge

- Related to the general "deploy-drift" pattern already known for this repo (see MEMORY.md: "JengoAGI deploy-drift gap — narrowed to 2 commits"), but this is a config-data drift, not a code-version drift.
- Same underlying principle as `jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md` — jengo-agi is both the codebase under change AND the live process this session runs inside of, so touching its own live runtime state carries elevated risk vs. an ordinary project repo.

## Actionable Takeaways

- Before implementing any task that edits a jengo-agi runtime-owned config file (check `self-deploy-helper.ps1`'s `$runtimeOwned` list), verify via `git show origin/<base>:<path>` whether the file is actually git-tracked at all — don't assume the task's own "Technical notes" file path is authoritative.
- If untracked: implementing via the git-workflow the task describes is still correct (it's what was asked, and establishes tracking going forward), but flag the live/dev divergence explicitly rather than silently completing a manual-test checkbox that can't actually be verified through the PR alone.
- Filed follow-up JengoWork task 749 for a human decision on whether to reconcile the two copies (periodic export-to-git, or explicit "seed-only, never expect parity" documentation).

## Update 2026-08-26 (review round, PR #114 merged as 9a9df30)

- Live count correction: `C:\deployed\jengo-agi\project-configuration.json` had **42** entries at review time (not 26 — the running app kept adding boards between implementation and review). Task 749's description already carries the 42 figure.
- The live file **already contains an entry with a blank `ListId` (`""`, index 37 of 42)** — precisely the primary-key collision this task's spec warned about (`IsKnownProject`/`GetProject`/`DeleteProject` all key on `ListId`). Any reconciliation under task 749 must dedupe/repair that entry first; a naive "merge git copy into live copy" would inherit it.
- Review-side verification that works without booting the live orchestrator: a throwaway console project (`net9.0-windows` TFM — the JengoAGI csproj is `net9.0-windows7.0`, plain `net9.0` fails NU1201) referencing `JengoAGI.csproj`, deserializing the committed file with the same `PropertyNameCaseInsensitive` options as `ProjectConfigurationService.LoadConfiguration`, then asserting the `Enabled && MonitoredStatuses.Count > 0` poll-set exclusion. This is the right evidence shape for a config-file-only PR; `dotnet build` alone proves nothing about deserialization.
- Consumer on develop: `ProjectScaffoldService` (task 675, PR #116) hard-codes `JengoComponentsListId = "jengo-components"` and resolves it via `RepoCheckoutService.EnsureCheckoutAsync` → `GetProject` (OrdinalIgnoreCase) → `GitHubRepoUrl` clone under `Projects:CheckoutRoot`. The entry's `LocalFolderPath` being unset is fine — the clone path handles it. So the same live-copy gap that hides the dashboard entry also keeps `POST /api/projects/scaffold` returning its labeled "not registered" error in production until 749 lands.
