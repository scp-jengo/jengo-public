---
title: Verifying jengo-agi prompt-builder changes via a reflection harness (no live dispatch)
source: task 544 (jengo-agi, "make JengoWork a native prompt-builder target")
type: technique
date_integrated: 2026-08-19
tags: [jengo-agi, verification, reflection, prompt-builders, agentcoordinator]
relevance_to_jengo: AgentCoordinator.cs's Build*Prompt methods generate the exact prompt every dispatched agent (including the one that did this task) receives — a mistake there has system-wide blast radius, and there is no test project to catch a regression.
---

# Verifying jengo-agi prompt-builder changes via a reflection harness

## Core Claims
1. `AgentCoordinator.cs`'s `BuildTodoTaskPrompt`/`BuildReviewTaskPrompt`/`BuildWatchdogPrompt`/`BuildBacklogTaskPrompt` are `private static` methods taking only a `WorkItem` (plus, as of task 544, a `jengoWorkBaseUrl` string) — no DI, no live services, no network calls. This makes them fully invokable in isolation.
2. jengo-agi has no test project (single `JengoAGI.csproj`, `WinExe` output). A DoD line like "existing tests pass" is vacuously satisfied, but that does NOT mean the change is unverified-in-principle — a throwaway harness fills the gap the missing test project leaves.
3. A "no-op if merged" self-referential note embedded in a prompt (e.g. `BuildJengoWorkApiNote`'s old citation of "PR #90 — check if merged, if so this note is stale") rots exactly like any other comment: nobody re-checks it once written. It should be treated as a live claim to verify, not trusted prose, whenever you're already touching that block for an unrelated reason.

## Key Concepts
- **Reflection harness**: a throwaway console project (`OutputType=Exe`, `<ProjectReference>` to the target `.csproj`) that uses `System.Reflection` (`BindingFlags.NonPublic | BindingFlags.Static`) to invoke private static methods directly, bypassing the need to host the real app, its DI container, or its DB.
- **Before/after diff via `git stash`**: build the harness once against the edited code (capture "new" output), `git stash` the edit (restores pre-change code in the SAME worktree), rebuild, rerun the harness (capture "old" output), `git stash pop`, then `diff` the two output sets. This proves regression-safety for the unchanged code path without needing a second checkout.

## Architecture / Mechanism
1. Write a minimal `.csproj` in a scratch directory (e.g. `C:/temp/verify-prompts-<taskId>/`) targeting the SAME TFM as the app (`net9.0-windows` here — a mismatched TFM fails to reference cleanly) with `<ImplicitUsings>enable</ImplicitUsings>` (needed for `File`/`Directory`/`Console`/`Activator` without manual `using` statements) and a `<ProjectReference>` to the app's own `.csproj` by absolute path.
2. `Program.cs` builds a `WorkItem` via `Activator.CreateInstance` + `PropertyInfo.SetValue` per property (works for a `public class` with public settable properties even though the harness has no compile-time reference to the type's constructor shape beyond `typeof(...)`), then calls each target method via `MethodInfo.Invoke(null, args)` — `GetParameters().Length` lets one invoker function handle methods whose signature changed mid-session (e.g. gained a second parameter) without hardcoding arg count per method.
3. Write each invocation's return string to its own file (e.g. `clickup_BuildTodoTaskPrompt.txt`) rather than printing to stdout — multi-KB prompt text is easier to `diff`/`grep` from files than to scroll through terminal output.
4. Run once against the edited tree → capture to `out_new/`. `git stash` (only the tracked-file edits; leave the harness itself OUTSIDE the repo so stash doesn't touch it) → rebuild → rerun → capture to `out_old/`. `git stash pop` to restore. `diff` file-by-file.
5. Delete the scratch harness directory when done — it's not part of the deliverable and doesn't belong in the PR.

## Implications for Jengo
- This pattern generalizes to ANY future `AgentCoordinator.cs` prompt-builder change: run the harness before touching anything (baseline), make the edit, run again, diff. It turns "I read the diff and it looks right" into a machine-checked regression proof, which is exactly what the VERIFICATION GATE section of every dispatch prompt already demands for code changes generally — this is just how to satisfy that gate when the code under test IS the prompt-generation logic itself and there's no test project.
- The stale-PR-citation finding (BuildJengoWorkApiNote's `[EVIDENCE GATE]` section citing PR #90 as the unlanded fix, when PR #90 is unrelated to a different task, and the real fix — PR #87 — was already merged) is a small but concrete instance of "self-referential status notes embedded in prose rot silently." Worth a periodic sweep of `AgentCoordinator.cs` for any `gh pr view <N> ... if merged, this note is stale` — style claim and actually running the check named in its own text.

## Connections to Existing Knowledge
- `jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md` — same "don't boot the live orchestrator, build a scratch harness instead" principle, applied there to HTTP endpoints via Kestrel; this doc is the reflection-based sibling for pure in-process static logic with no HTTP surface at all.
- `headless-verify-internal-startup-migration-via-projectreference-console-harness.md` — same `<ProjectReference>`-from-a-console-app technique, applied there to a `public static` migration method; this doc extends it to `private static` methods via reflection.

## Actionable Takeaways
- Default to this pattern (not "read the diff carefully" alone) whenever editing `AgentCoordinator.cs`'s prompt builders, given their system-wide blast radius and jengo-agi's total absence of a test project.
- Treat any "if X, this note is stale" self-check embedded in a prompt as a TODO to actually run, not as already-verified prose, whenever touching the surrounding block.
