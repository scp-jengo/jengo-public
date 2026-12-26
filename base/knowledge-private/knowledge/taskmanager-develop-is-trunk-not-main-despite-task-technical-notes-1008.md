---
title: <github-org>/taskmanager's real trunk is develop, not main, despite a task's own "Technical notes" claim
source: JengoWork task 1008 (per-task automated check re-verification), PR #33 review session, 2026-09-01
type: pattern
date_integrated: 2026-09-01
tags: [taskmanager, jengowork, base-branch-gate, stale-task-metadata, code-review]
relevance_to_jengo: taskmanager is one of Jengo's own primary boards (JengoWork board 3) — a wrong base branch here doesn't just risk one bad merge, it risks develop silently falling behind main's stale deploy snapshot exactly the way it did on coachingplatform (PRs #23-#25).
---

# <github-org>/taskmanager's real trunk is develop, not main

## Core Claims
1. Task 1008's own "Technical notes" stated `Repo <github-org>/taskmanager (C:\projects\taskmanager, pushes to main)` — this is stale/wrong as of 2026-09-01.
2. The repo's actual `default_branch` (per `gh api repos/<github-org>/taskmanager`) is `develop`. Live history shows ordinary feature PRs (#3 "opaque board/task IDs", #34 "clickable links") merging into `develop`; `main` only receives periodic release merges (PR #32, "Merge pull request #32 from <github-org>/develop").
3. PR #33 (task 1008's implementation) was opened against `main` by the implementing session, presumably trusting the task's own technical notes rather than checking live repo state.

## Key Concepts
- **Base-branch gate** (already a standing review-protocol check): before merging any PR, verify its base branch against the repo's actual `default_branch` and recent merge history — never trust a task description's "Technical notes" field for this, since it's write-once boilerplate that goes stale the moment repo convention shifts and nothing re-validates it.
- This is the SAME failure class documented for `iam-system-no-main-branch-develop-is-trunk.md`, but the inverse shape: there, `main` doesn't exist at all; here `main` exists and looks plausible (has commits, gets merges) but is the deploy line, not the integration branch — easier to mistake for "the" trunk than a repo with no main at all.

## Architecture / Mechanism
Confirmed via three live checks, all cheap:
1. `gh api repos/<owner>/<repo> --jq .default_branch` → `develop`.
2. `gh api repos/<owner>/<repo>/compare/main...develop --jq '{ahead_by,behind_by,status}'` → `diverged` (both sides had unique commits — main had a stale release-merge marker, develop had moved on with 2 more feature merges).
3. `gh api repos/<owner>/<repo>/compare/develop...main --jq '.commits[].commit.message'` → the one commit unique to main was literally titled "release: ... (#31)" merging `develop` into `main` — a smoking gun that `main` is the deploy line, not where feature PRs belong.

Recovery followed the review protocol's own BASE-BRANCH GATE steps exactly: merge `main` into `develop` first (`gh api -X POST .../merges -f base=develop -f head=main`) since it was genuinely behind by 1 commit, confirmed the merge was a no-op content-wise (tree SHA matched develop's prior tree — the "release" commit was pure marker, no new content), then `gh pr edit 33 --base develop`, which surfaced a real 3-way conflict against a JUST-merged sibling PR (#3/#34, opaque task/board IDs) touching the same three files (`ClickUpV2Controller.cs`, `WorkItemsController.cs`, `frontend/src/api.ts`) — resolved by combining both sides' fields (every conflict was pure field-addition, e.g. `ItemDto` needing both `PublicId` and `CheckUrl/CheckAssertion/RegressionCount`), rebuilt, retested (86/86 backend, tsc clean, vite build clean, 10/10 vitest), then merged clean.

## Implications for Jengo
- Never skip the BASE-BRANCH GATE just because a task's own "Technical notes" names a branch explicitly — that field is written once at refinement time and nothing re-validates it against live repo state before a review session trusts it. Task 1008's notes were probably accurate when task 1008 was refined, then went stale once this repo's convention solidified around `develop` (visible from PR #3's own AGENT_PROGRESS.md entry: "Retargeted to `develop` (the repo's current integration branch)" — a DIFFERENT session had already hit and fixed this exact drift for a DIFFERENT PR days earlier, and nothing propagated that fact back into task 1008's own stale notes).
- On taskmanager specifically: assume `develop` is the real trunk going forward regardless of what any individual task's "Technical notes" field claims, and re-run the three live checks above if a task ever states otherwise.

## Connections to Existing Knowledge
- `iam-system-no-main-branch-develop-is-trunk.md` — the "develop is the real trunk" pattern, no-main variant.
- `coachingplatform-*` merge-freeze notes referenced in MEMORY.md — the exact failure mode (agents basing PRs on `main` because `develop` "looked behind," making `develop` staler) that the review protocol's BASE-BRANCH GATE step exists to prevent; this session is a clean confirmed instance of the gate catching it before any damage, rather than after.

## Actionable Takeaways
- When reviewing any taskmanager PR, run `gh api repos/<github-org>/taskmanager --jq .default_branch` as a first-class check, not an afterthought — don't rely on task metadata.
- When a task's own "Technical notes" state a repo convention as fact ("pushes to X"), treat it exactly like any other pre-review claim in the CHANGES-REQUESTED verification protocol: cheap to falsify, worth falsifying before acting on it.
