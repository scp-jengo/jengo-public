---
title: JengoWork/TaskManager board has no list→repo mapping in the refinement skill
source: task 46 (JengoWork board 3, "Add value, effort, and an auto-calculated priority score to tasks")
type: discovery
date_integrated: 2026-08-09
tags: [clickup-refinement, jengowork, taskmanager, repo-mapping]
relevance_to_jengo: every future BACKLOG-workflow dispatch on JengoWork board 3 re-runs a full Explore delegation just to rediscover a repo location that is already known and stable
---

# JengoWork/TaskManager board has no list→repo mapping in the refinement skill

## Core Claims

1. JengoWork (`<internal-url>`) is a self-hosted, ClickUp-v2-compatible task manager whose own backlog is worked by Jengo the same way a ClickUp backlog is — via `clickup-refinement.md`, with only the API base URL/key swapped per the "JENGOWORK TASK — API ROUTING OVERRIDE" header injected into the task prompt.
2. `clickup-refinement.md`'s Phase 1 list→repo table (the block starting "From the response, extract `list.id`. Map list → repo via `internal.yaml`...") has zero entry for JengoWork's own board (`list.id = "3"`, board name "TaskManager"). A refining agent has no fast path to the repo and must fall back to a full Explore delegation every time.
3. The repo is real, stable, and already has prior-session documentation scattered across several `taskmanager-*.md` knowledge docs (e.g. `taskmanager-github-repo-exists-<github-org>-869e-task39.md`, `taskmanager-local-dev-bypass-auth-playwright-verification.md`, `taskmanager-boards-have-zero-access-control-model.md`) — but none of those are wired into the refinement skill's own lookup table, so the skill itself doesn't route an agent to them.

## Key Concepts

- **Local repo:** `C:\projects\taskmanager` — confirmed live checkout on this machine (`git remote -v`, `git log -1`), single repo with backend + frontend as sibling folders (`TaskManager.Api/`, `frontend/`).
- **GitHub:** `<github-org>/taskmanager` (private). Convention: single-maintainer internal tool, commits go directly to `main`, no PR ceremony — do not force the worktree+PR workflow onto it.
- **Stack:** ASP.NET Core (.NET 10) + EF Core/SQLite backend with NO EF migrations (schema self-heals via guarded `CREATE TABLE IF NOT EXISTS` / `ALTER TABLE` in `Program.cs`); React 19 + TypeScript + Vite frontend.
- **Board 3 is JengoWork's own dogfooding board** — its `todo`/`backlog` tasks are feature requests for the TaskManager app itself, not external client work.

## Key Relations

- JengoWork board id `3` → repo `C:\projects\taskmanager` / `<github-org>/taskmanager` — same kind of fact `internal.yaml` encodes for ClickUp lists, just missing from the equivalent table.
- The "API ROUTING OVERRIDE" header in the dispatch prompt only tells the agent how to talk to the JengoWork task API — it says nothing about which codebase the ticket's actual work lands in. Those are two separate resolution steps and only the first one is currently automated.

## Architecture / Mechanism

`clickup-refinement.md` Phase 1 resolves `list.id` → repo via a hardcoded markdown table (ClickUp lists) plus an `internal.yaml` fallback. JengoWork tickets never reach `internal.yaml` at all (that file only covers ClickUp-mapped projects) and the hardcoded table has no JengoWork section. The only reason this session found the repo quickly was a lucky `Glob` hit on a known file name (`BoardsController.cs`) confirmed by a parallel Explore agent — not the documented procedure.

## Implications for Jengo

Every JengoWork refinement (and, by the same gap, every JengoWork `todo`/`review` dispatch that also needs the repo) currently pays for a fresh Explore delegation or a lucky glob to re-derive a fact that hasn't changed across at least 4 prior sessions (39, 41, 43/44/45 all reference `TaskManager.Api`/`frontend` paths already). This is pure waste and, worse, is a source-of-truth risk if two sessions ever glob-guess a slightly different path.

## Connections to Existing Knowledge

- `taskmanager-github-repo-exists-<github-org>-869e-task39.md` — establishes the repo exists and the direct-to-main convention.
- `taskmanager-local-dev-bypass-auth-playwright-verification.md` — local dev/verification recipe.
- `taskmanager-boards-have-zero-access-control-model.md` — architecture note referenced while investigating task 44 in parallel.
- `jengo-registry-machine/projects/PROJECT_MASTER_MAP.md` (lines ~436-504) — has the fullest consolidated write-up (deploy topology, API surface, known boards) but is NOT itself linked from `clickup-refinement.md`, and its own "Local Path" line is stale (`E:\projects\taskmanager`, this machine has no E: drive) relative to the real `C:\projects\taskmanager` checkout.

## Actionable Takeaways

- Added a JengoWork/TaskManager row to `clickup-refinement.md`'s Phase 1 repo table (this session) so future refinements resolve the repo in one lookup instead of an Explore delegation.
- `PROJECT_MASTER_MAP.md`'s stale `E:\projects\taskmanager` local-path line should be corrected to `C:\projects\taskmanager` next time that file is touched (not fixed this session — out of scope for a refinement pass, flagged here so it isn't lost).
