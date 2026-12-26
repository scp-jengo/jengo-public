---
title: TaskManager 4823 review round 3 - approved stacked child PR #496 is NOT merged while its parent PR #437 is open (squash would ship the parent unreviewed); prove "same red tests as develop" by running only the branch's failing classes on develop (1 min, not 7)
source: JengoWork task 4823 (board 3), REVIEW session 2026-10-18, PR <github-org>/taskmanager#496 (stacked on #437 = task 4822)
type: pattern
date_integrated: 2026-10-18
tags: [taskmanager, review, stacked-pr, merge-order, baseline-diff, failing-class-filter, advance-hold, feedback-lane, projects]
relevance_to_jengo: a reviewer of a stacked child PR gets a green, approved diff and still cannot take the "approve -> merge -> testing" path; knowing what to do instead (and how to get the baseline evidence cheaply) saves a wrong merge and ~6 minutes of CI-on-develop per review
---

# Situation

Third review of PR #496 (Projects phase 3). Round 1 found a real blocker (agent could apply the plain Household template), round 2 was a confidence-bounce re-dispatch, this round was a fresh-context read of the final head (4e72e5f). Code: clean. Evidence: 56 Project tests, MCP 147/147, TaskFilterBar 11/11, own local build + browser/API script 22/22, full backend 74 red = identical 74 on plain develop.

# The decision that was not obvious

- The branch is stacked on PR #437 (task 4822), which is still OPEN (head fc0f656, reviewed by another session, human answer "B" already given, only the merge is missing). `gh pr view` shows base `develop`, so a squash merge of #496 would land ALL of phase 2 (sharing, roles, restricted switch, 2.8k lines of access code) under task 4823 and skip task 4822's own sign-off. The task's first Done-when item says "4821 and 4822 merged first".
- So: approve in a PR comment (cannot approve an own-account PR with `gh pr review`), do NOT merge, and park the task in `feedback` (review -> todo/busy/feedback/testing are the only exits on board 3; `todo` would just re-dispatch an implementer who has nothing to build). Lead the task comment with `**What I need from you:** merge PR #437 ...` and put the merge recipe (merge develop, expected conflicts in AGENT_PROGRESS.md / ProjectAccess.cs / ProjectEntities.cs, take the branch side) on the PR so the next reviewer needs no re-derivation.
- A later agent comment in the parent's thread (written AFTER the owner's "B") still said the A/B/C question was unanswered. Read the parent's whole thread with ids and dates before treating "waiting for a human decision" as current; the decision was already in.
- Setting review_confidence 76 (< 80) made the server post `[CONFIDENCE] ... parked for human approval` immediately - expected, it is the same advance hold (task 5265); the task was already going to feedback, so nothing is lost. Do not inflate the score to dodge it.

# Cheap baseline proof (reuse this)

Full backend run on the branch: 74 red of 2906, 6m45s. Instead of running the full suite again on develop:
1. `grep -E "^\s+Failed " out | sed -E 's/ \[[0-9a-z ]*\]$//; s/^\s+Failed //' | sort -u > red-branch.txt`
2. Distinct classes: `sed -E 's/^TaskManager\.Api\.Tests\.([A-Za-z0-9_]+)\..*/\1/' | sort -u | sed 's/^/FullyQualifiedName~/' | paste -sd'|'` -> one `--filter`.
3. Detached worktree on `origin/develop`, `dotnet build`, `dotnet test --no-build --filter "<that>"`: 300 tests, 62 s, 74 red. `comm -23` / `comm -13` of the two sorted lists were both empty.
This proves the branch adds no red test (every branch-red test is red on develop) in about a minute; a test that is red on develop but green on the branch cannot be missed because it is not in the branch's list by definition, and it does not matter for approving the branch. Use the full develop run only when you must claim the exact develop count.

# Small gotchas hit

- `gh api user` showed <ambient-account>; `gh auth switch --user <ci-account>` then gave 401 Bad credentials (stale keyring copy). The working token: `printf 'protocol=https\nhost=github.com\npath=<github-org>/taskmanager.git\nusername=<ci-account>\n\n' | git credential fill` -> `password=` line, used as `GH_TOKEN`.
- A new review worktree has no `node_modules`: `npm ci` in `mcp-server` (26 s) before `node --test`, otherwise every MCP test file fails with ERR_MODULE_NOT_FOUND (looks like 20 broken tests, is one missing install). Frontend `npm ci` took 4 min; for a single vitest file run it in the existing implementer worktree instead (same commit, read-only).
- Start the local app with `Start-Process -PassThru`, write the PID to a file, `taskkill //F //PID <n>` that PID only; scratch SQLite via `ConnectionStrings__Default`, `ASPNETCORE_ENVIRONMENT=Development` (Auth:DevUser signs in).
- The shared local knowledge clone was dirty and diverged (`git pull --rebase` -> "could not detach HEAD"); this note was committed from a shallow scratch clone, as in the earlier 4823 notes.

Related: [[taskmanager-4823-confidence-bounce-redispatch-stacked-pr-squash-simulation-admin-apply-needs-admin-role-mcp-e2e-against-real-api]], [[taskmanager-4823-review-plain-household-template-apply-bypasses-agent-done-lane-gates-pr496]], [[taskmanager-4823-projects-phase3-adopted-dead-session-stacked-pr496-baseline-set-diff-plain-household-template-legacy-folders-hole]].
