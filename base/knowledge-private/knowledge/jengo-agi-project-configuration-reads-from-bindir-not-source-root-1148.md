---
title: jengo-agi's ProjectConfigurationService reads project-configuration.json from the build output directory, not the source root
source: task 1148 (jengo-agi, Pipeline tab Inactive Projects group-collapse), round 2
type: discovery
date_integrated: 2026-09-03
tags: [jengo-agi, testing, verification, config, gotcha]
relevance_to_jengo: jengo-agi is Jengo's own orchestration codebase — this gotcha will recur on any future task that needs to locally verify Pipeline/Projects-tab behavior against a specific project-configuration.json shape.
---

# jengo-agi's ProjectConfigurationService reads from bin/, not the checked-out source file

## Core Claims

1. `Services/ProjectConfigurationService.cs`'s constructor sets
   `_configFilePath = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "project-configuration.json")`
   — i.e. it always reads from the BUILD OUTPUT directory
   (`bin/Debug/net9.0-windows/project-configuration.json` for a Debug build), never from the
   source-root copy a worktree checks out at `<repo>/project-configuration.json`.
2. The build process copies the source-root file into `bin/` once at build/publish time. After
   that, the two copies are independent — editing the source-root file has **zero effect** on a
   running instance until the next build re-copies it.
3. `bin/` is gitignored (`.gitignore:12: [Bb]in/`), so patching the bin-dir copy for local
   verification never touches tracked state and never shows up in `git status`/`git diff`.

## Implications for Jengo

- **When locally running a jengo-agi worktree to verify Pipeline/Projects-tab UI behavior against
  a specific project shape** (e.g. "does this render correctly when a project has a
  `JengoWorkListId`"), editing `<worktree>/project-configuration.json` does nothing observable —
  the running instance still reads whatever was last built into `bin/Debug/net9.0-windows/`.
  Patch `bin/Debug/net9.0-windows/project-configuration.json` directly instead (back it up first,
  restore it after — it's gitignored so nothing needs committing either way), then restart the
  process so it re-reads the file at startup (no file-watcher was found on this path).
- This is the jengo-agi-specific instance of the general "isolated harness, don't boot the live
  orchestrator twice" caution already documented for this same repo — see
  [[jengo-agi-isolated-harness-verify-without-booting-live-orchestrator]] (CLAUDE.md's own
  testing-tools list, task 869eh4k39): both are about not confusing what you *edited* with what
  the *running instance* actually observes.
- Cheap diagnostic for "why isn't my config edit showing up": `find . -iname
  project-configuration.json` — if it returns more than the one expected source-root hit, check
  which one the service's constructor actually reads before assuming the running app is stale or
  the feature is broken.

## Connections to Existing Knowledge

- Sibling to the general jengo-agi harness caution (task 869eh4k39) and to
  `jengo-agi-per-project-config-extension-point-1144.md` (same file, different concern — this one
  is about the read PATH, that one is about the schema).

## Actionable Takeaways

- Before patching `project-configuration.json` for any local jengo-agi verification, patch the
  `bin/<Config>/<TFM>/` copy, not the source-root one — confirm which one the running process
  reads if in doubt (`grep -n "_configFilePath" Services/ProjectConfigurationService.cs`).
