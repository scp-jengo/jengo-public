---
title: KnownProjectContextHarness's GetJengoRoot() override silently blanks any new on-disk lookup
source: task 1959 (jengo-agi, per-stack coding rules in TODO-dispatch prompts)
type: pattern
date_integrated: 2026-09-07
tags: [jengo-agi, testing, harness, GetJengoRoot, false-negative]
relevance_to_jengo: reusable pitfall for any future AgentCoordinator prompt-builder change verified via tools/KnownProjectContextHarness
---

# KnownProjectContextHarness's GetJengoRoot() override silently blanks any new on-disk lookup

## Core Claims
1. `tools/KnownProjectContextHarness/Program.cs` points `AgentCoordinator.GetJengoRoot()` at a
   throwaway temp directory (via a `configuration.json` it writes at startup) so its knowledge-notes
   fixture tests are hermetic and don't touch the real `jengo-knowledge-private` checkout.
2. Any OTHER service added later that also resolves paths through `GetJengoRoot()` (e.g. a new
   `StackRulesService` reading `jengo-system-private/rules/stacks/*.md`) inherits that same fake
   root inside this harness — not just `KnownProjectContextService`.
3. If the harness doesn't also seed that new service's real on-disk files into the fake root, every
   assertion checking for that service's output fails — and the failure looks exactly like "detection
   logic is wrong" (empty/missing block) even when the detection logic is completely correct.

## Key Concepts
- **`GetJengoRoot()`**: `AgentCoordinator`'s single source of truth for "where is the jengo-*
  repo tree", overridable via a `configuration.json` sitting next to the built harness exe.
- **Fixture mirroring**: copying the real files a new service depends on into the harness's fake
  root at startup, the same way the harness already seeds fake knowledge-note `.md` files.

## Key Relations
- `KnownProjectContextService.MatchingKnowledgeNoteLines` and `StackRulesService.BuildRulesBlock`
  are structurally the same shape (both do `Path.Combine(AgentCoordinator.GetJengoRoot(), ...)`
  then read `.md` files) — any future service following this shape needs the same seeding.

## Implications for Jengo
Before writing new assertions in this harness for ANY service that reads real on-disk content
under `GetJengoRoot()`, check whether the harness's `tempJengoRoot` already contains what that
service needs. If not, copy the real files in at startup (see the `realStacksDir`/`tempStacksDir`
block added for task 1959) rather than debugging the "wrong" detection logic first.

## Connections to Existing Knowledge
- Sibling to the general "isolated fixture, not the live checkout" testing philosophy already
  used by this harness for knowledge notes and `project-configuration.json`.

## Actionable Takeaways
- When extending `KnownProjectContextHarness` for a new `AgentCoordinator`-adjacent service: grep
  the new service for `GetJengoRoot()` calls first, and mirror any real files it reads into
  `tempJengoRoot` before writing assertions against it.
- Separately (minor, not actioned this session — out of scope): the harness has a pre-existing
  test-isolation gap where `ProjectConfigurationService` persists mutations (e.g. the
  `UpdateProjectFull` DoR/DoD round-trip test) into its `bin/Debug/.../project-configuration.json`
  OUTPUT copy, which MSBuild does not overwrite on a no-op rebuild — so a second `dotnet run`
  without `dotnet clean` can start from a previous run's mutated state and fail an assertion that
  passes cleanly on a fresh build. Reproducible on the original file, unrelated to any specific
  task's changes; worth a real fix (e.g. always recreate `project-configuration.json` fresh at
  harness startup instead of relying on MSBuild's content copy) if this harness gets touched again.
