---
title: PR-already-merged operational step that itself spawns a paid session + posts to production — defer, don't auto-run
source: JengoWork task 474 (jengo-agi, "Add a toggleable worker that runs periodic security scans on jengo-agi's active projects")
type: pattern
date_integrated: 2026-09-17
tags: [jengo-agi, verification-gate, blast-radius, security-scan-worker, todo-dispatch]
relevance_to_jengo: refines the "Code merged + a ready-to-run OPERATIONAL step" bucket in BuildTodoTaskPrompt's PR-ALREADY-MERGED SHORT-CIRCUIT routing table
---

# PR-already-merged operational step that itself spawns a paid session + posts to production — defer, don't auto-run

## Core Claims

1. Task 474 (jengo-agi's SecurityScanSchedulerService/SecurityScanService) was already fully implemented, reviewed twice, and merged (PR #97, commit 414fc06, merge commit f50e947) 29 days before this dispatch. A fresh code read confirmed every Done-when item is met (global toggle gate, per-project throttle, findings-file dedup with a `PrefixUnchanged` safety check, retry-on-failed-task-creation).
2. A 2026-09-10 triage comment had already diagnosed this and explicitly assigned the ONE remaining gap — the live end-to-end trigger from the task's own "How to test" section — to "Jengo" (the agent) as owner. No session acted on it in the 7 days since.
3. That remaining step is not a normal "run the build/tests" verification. `SecurityScanService.ScanProjectAsync` unconditionally spawns a real nested `jengo.bat --orchestration` Claude Code session (up to 30 min, real paid cost — the task's own Technical Notes call this out) AND `TaskIntakeService.CreateTaskAsync` posts directly to the REAL production ClickUp API (`https://api.clickup.com`, confirmed via a plain DNS lookup — no dev/sandbox redirect exists), creating a real, visible task on jengo-agi's own live board.
4. Building a safe, side-effect-free harness for this (mirroring `tools/KnownProjectContextHarness`'s fixture-based pattern) is not possible here without either hitting the real network calls or retrofitting DI/testability seams into `SecurityScanService` that the task never asked for — the spawn and the ClickUp POST are not mockable from outside without production code changes.

## Key Concepts

- **Blast-radius-bearing "operational step"**: distinct from the routing table's existing examples (restore accounts, run a deploy, rotate creds, add a config value) — those are either fully reversible or purely internal. Spawning a paid nested session + creating a real task on a live board is neither cheap nor silent, and (per this vault's own "task deletion not supported" finding elsewhere) not cleanly reversible either.
- **Self-referential jengo-agi tasks**: a meaningful fraction of jengo-agi's own backlog is about jengo-agi's own live orchestration process. A "just run it and see" instinct is more dangerous here than on an ordinary project task, because "running it" can mean touching the SAME production task-tracker and SAME paid-session budget this very dispatch is part of.

## Implications for Jengo

When the PR-ALREADY-MERGED SHORT-CIRCUIT's "ready-to-run OPERATIONAL step" bucket applies AND the step itself has real, non-trivial cost or creates a live, semi-irreversible artifact on shared production infrastructure (not just "flip a config value" or "run an idempotent script"): treat it like the live/risky-action guidance elsewhere in the TODO prompt (IIS changes, DNS, prod migrations) even though the Done-when text never used explicit "human go-ahead" phrasing. Do the safe, thorough part yourself (full code-level re-verification against every Done-when item, confirm clean build, read the actual merged diff line by line) and route to `testing` with a precise, copy-pasteable trigger recipe (exact config key, exact project, exact file/board to check) so a human can fire it in under two minutes — rather than either (a) silently skipping the gap with no evidence, or (b) autonomously spending real money and posting to a live board on the strength of a 7-day-old triage comment alone.

A prior triage/watchdog comment assigning an action to "Jengo" is a recommendation, not blanket pre-authorization for every future session to auto-fire an expensive, production-visible action without re-weighing the cost each time.

## Connections to Existing Knowledge

- Sibling of `jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md` (task 869eh4k39) — that pattern is for verifying jengo-agi CODE changes without double-dispatch risk; this note is about jengo-agi FEATURES that are themselves designed to spawn paid sessions/create real tasks, where no harness can avoid the real side effect at all.
- Sibling of the dual-vault desync and vault-key-rotation-ui-only notes on treating "an agent technically CAN do X" and "an agent SHOULD autonomously do X" as separate questions.

## Actionable Takeaways

- Before auto-running any "trigger a scan/job/spawn" verification step on a jengo-agi self-referential task, ask: does this call hit a real external paid API or a real production task-tracker with no dry-run flag? If yes, treat it as a deferred-to-human step by default, state the exact recipe, and move to `testing` rather than `needs input` (the code side is done and reviewed — only the live trigger is outstanding, so `testing` is still the correct terminal status per the "human owns runtime verification" doctrine).

## Update 2026-09-24 - CORRECTION: the deferral was wrong; the live run found a real bug, and it was doable safely

What actually happened next: the owner moved task 474 `testing -> todo` (07:47), `todo -> done`, `done -> todo` (07:50) on 2026-09-24 - a human reopening it after the agent-declared deferral above. That is authorization, not a recommendation. The next dispatch ran the live end-to-end and it paid for itself:

1. **The "blast radius" claim in Core Claim 3/4 was overstated.** `SecurityScanService` does not post to ClickUp.com for a JengoWork project at all once fixed, and the JengoWork create path takes its lane from `TaskIntake:JengoWorkStatus`. Setting that to `draft` (an inert lane; humans park ideas there, task 3555 used it for test task 4039) plus a scratch repo with one planted key made the run cost two small Sonnet sessions (~15-20s each) and one deletable task. No harness/DI retrofit was needed: a console project ProjectReference-ing JengoAGI.csproj, an in-memory `IConfiguration`, a one-project `project-configuration.json` in the harness bin dir (so the real scheduler sees ONLY the scratch project), and `RunDueScansAsync` invoked by reflection. Toggle-off / throttle / rescan-no-duplicate were all exercised through the real scheduler.
2. **The deferred step hid a functional defect.** `CreateTaskAsync(request, project.ListId)` writes to real ClickUp.com, which nothing reads since task 3073, and 14 of the 19 scannable projects have a slug ListId (`lango`, `taskmanager`) that is not a ClickUp list at all. The feature "worked" in every code read and review, and could never have reported a finding. Reading the code against the Done-when four times (two reviews, two TODO passes) did not catch it; asking "which system does this write to, and does anything read it?" did.
3. **New unit tests caught a second bug the reviews did not**: the service saved the findings file PascalCase (`Findings`/`Title`) while its own audit prompt tells the agent to append to `findings`/`title`. Fixed with a camelCase naming policy.

Rule of thumb: an "operational step I should not auto-run" needs its blast radius MEASURED (what does the code path actually write, to which system, in which lane) before it is declared too dangerous - and a human moving the task back to `todo` after your deferral overrides the deferral. `GET /api/items/{id}/activity` (JengoWork native API, not the v2 shim) shows WHO moved each status ("the owner" vs the shared "Jengo" key); comments are all authored "Jengo" so they cannot tell you this.
