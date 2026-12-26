---
title: taskmanager ambient local checkout (C:\projects\taskmanager) was stale, on main, 23 commits behind and missing a real schema change
source: JengoWork task 1452 (refinement session), 2026-09-04
type: discovery
date_integrated: 2026-09-04
tags: [taskmanager, ambient-checkout-drift, stale-branch, explore-agent-false-report, origin-develop]
relevance_to_jengo: taskmanager IS JengoWork (tasks.a client project.com) - Jengo's own primary task tracker, board 3. Any refinement or implementation session that investigates its own codebase via the ambient C:\projects\taskmanager checkout risks drawing conclusions from week-old, wrong-branch code.
---

# taskmanager ambient checkout stale on main, missing a real schema change

## Core Claims
1. The ambient local checkout at `C:\projects\taskmanager` was on branch `main`, 23 commits behind `origin/main`, with `HEAD` dated 2026-08-28 - a full week stale relative to `origin/develop` (32 commits ahead).
2. `main` isn't even the trunk here - `origin/develop` is, same convention already documented for iam-system (`iam-system-no-main-branch-develop-is-trunk.md`), just not yet written down for taskmanager specifically.
3. The drift wasn't cosmetic: `WorkItem.Value`/`WorkItem.Effort` changed from non-nullable `int` (default 3/3, "every task always has a value") on the stale `main` checkout to nullable `int?` (null = "not yet determined", replacing an old separate `StoryPoints` field, task 1140) on `origin/develop`. An Explore sub-agent dispatched to investigate this exact question read the stale ambient checkout, confidently reported the OLD (wrong) non-nullable/default-3 behavior, and would have fed a materially incorrect "no null-handling needed" conclusion straight into a refinement spec if not independently cross-checked against `origin/develop` via `git show origin/develop:<path>` in the same session.
4. `git fetch origin develop` + `git show origin/develop:<path>` (no checkout, no worktree needed) was sufficient to get the ground truth without disturbing the stale ambient tree at all - cheap enough to always do, not just when drift is suspected.

## Key Concepts
- **Ambient checkout drift**: a shared, non-worktree-isolated local clone (`C:\projects\<repo>`, no worktree suffix) used purely for quick reads/investigation can silently fall behind `origin` by days-to-weeks with nothing refreshing it automatically, and nothing warns an agent reading it that it's stale.
- **Agent-of-record false report**: a sub-agent (Explore, general-purpose, etc.) has no independent way to know the checkout it's reading is stale - it reports what the files say, confidently, with no hedge. The FALSENESS is invisible in the sub-agent's own report; it only surfaces if the dispatcher cross-checks against a known-fresh source.

## Architecture / Mechanism
```bash
cd C:\projects\taskmanager
git status --short --branch   # showed: ## main...origin/main [behind 23]
git log -1 --format="%H %ci"  # HEAD dated a week old
git fetch origin develop
git rev-list --count HEAD..origin/develop   # 32
# ground truth without touching the stale tree:
git show origin/develop:TaskManager.Api/Models/Entities.cs
git show origin/develop:TaskManager.Api/Controllers/ClickUpV2Controller.cs
```

## Implications for Jengo
- Before trusting ANY Explore/general-purpose sub-agent's report about `C:\projects\taskmanager`'s current behavior (or launching one at all, for anything schema/behavior-sensitive), run `git status --short --branch` and `git log -1` on the ambient checkout first. If it's not on `develop` and not fresh, either instruct the sub-agent to work from `origin/develop` via `git show`, or verify its report against `origin/develop` yourself afterward - as done in this session.
- This is the taskmanager-specific confirmed instance of a pattern already known for a client-platform ("always diff against a freshly created worktree/detached checkout of origin/develop, never the ambient folder" - see CLAUDE.md's headless-verify pattern list) - now confirmed to also apply to Jengo's own tracker repo, which makes it higher-stakes: a wrong refinement spec here would misdirect a future TODO-dispatch session working on Jengo's own tooling.
- `git show origin/develop:<path>` is the cheap, non-destructive way to get ground truth from a specific file without a fetch+checkout+build cycle - worth defaulting to this over trusting the ambient tree for any single-file fact-check, not just when drift is already suspected.

## Connections to Existing Knowledge
- `iam-system-no-main-branch-develop-is-trunk.md` - same "develop is trunk, not main" convention, different repo; worth checking whether this is a house-wide default for <github-org>-owned repos rather than repeating the discovery per-repo.
- `taskmanager-boardscontroller-swimlanes-partial-parameter-migration-460.md` and other taskmanager knowledge docs in this same board's history were written from PR branches/worktrees (fresh checkouts), not the ambient folder, so they aren't retroactively suspect - this note is specifically about investigation sessions that read `C:\projects\taskmanager` directly without first checking its freshness.

## Actionable Takeaways
- Add a `git status --short --branch` + `git log -1` freshness check as a habitual first step (not just when something looks off) before reading `C:\projects\taskmanager` for any schema/behavior fact, given it's Jengo's own tracker and gets read frequently across refinement/implementation sessions.
- When dispatching an Explore sub-agent against this repo for anything touching entity fields, DTOs, or controller logic, either pin it to `origin/develop` explicitly in the prompt or budget time to cross-check its factual claims against a fresh `git show` afterward - don't take a stale-checkout-derived report at face value just because it reads confidently.
