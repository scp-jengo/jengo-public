---
title: TaskManager 4823 review (PR #496) - a new "plain" template mode in SwimlaneTemplateApplier let an agent reset a done lane's kind and wipe the DoD, a gate bypass hidden behind a standard-board guard; found with a direct-DB agent probe
source: JengoWork task 4823 (board 3), REVIEW session 2026-10-18, PR <github-org>/taskmanager#496 (stacked on PR #437 = task 4822)
type: pattern
date_integrated: 2026-10-18
tags: [taskmanager, review, gates, agent-bypass, swimlane-templates, laneKind, household-template, throwaway-probe, stacked-pr]
relevance_to_jengo: any reviewer of a TaskManager change that adds a mode to a shared writer (template apply, bulk move, import) can reuse "list the agent-only rule on the direct write path, then probe the shared writer as an agent on a board that is NOT the default one"; also the set-diff recipe for a red develop and the stacked-PR verdict
---

# What the PR did and what was wrong

PR #496 adds a built-in "Household" template (To Do / Doing / Done / Later) and makes it authoritative when applied
to an existing board: `SwimlaneTemplateApplier.ApplyAsync` has a `HouseholdTemplate.IsPlain(template)` branch that
sets `LaneKind`/`LaneType`/`PhaseName` of every matched lane from the template and deletes ALL Definition of Ready /
Definition of Done rows and ALL lane policies of the board. Intent: board 84 (a software board) must stop asking a
family list for scores. Code, tests (17/17), MCP (147/147) and a 22/22 browser script were all green.

The hole: `SwimlaneTemplatesController.Apply` needs only 'full' on the board, and its agent guards cover removal of the
deployment lane (4767) and the auto-testing/acceptance lanes (5024) and, for non-admins, removal of graph lanes. The
plain branch is none of those. Meanwhile `BoardsController.UpdateSwimlane` runs `VerifyGateService.CheckLaneKindWrite`,
which 403s an agent that changes a lane's kind to/from `done`/`closed`, and `IamAuthorization.MayOverrideDataGates`
documents that "no flag may weaken" those agent gates. So the new branch was a second, unguarded writer of exactly
what the first writer forbids.

# How it was found (reusable)

1. Read the new branch, then asked: which agent-only rule protects the SAME field on the direct write path?
   (`CheckLaneKindWrite`, ChecklistItems need 'full', DeleteSwimlane guards.) The branch overwrote a field one of those
   rules reserves for humans.
2. Throwaway xUnit test (added, run, deleted before finishing): seed with the DbContext directly - a Board with lanes
   todo / busy / review / done(kind done) + one required DoD row + a task in todo, an agent User (IsAgent) with an API
   key and a `BoardAccess` at `Full` - using the `SwimlaneTemplatesTestFactory` pattern from `AutoTestGateApiTests`.
   Four calls as the agent: move task to done (403), PUT lane kind none (403, needs a `name` in the body or you get a
   400 validation error that looks like a refusal), apply Household (200), move task to done (200). After: done:none, DoD 0.
3. Why seed the DB instead of using the API: a board created through the API gets the full 17-lane template, and the
   existing graph guards (`TransitionGraphGuard`, `CommercialGate`) 403 a non-override actor when protected lanes are
   empty - so the bypass is invisible on a standard board and only appears on a simple board, or one whose protected
   lanes all hold tasks. Probe the non-default shape.

Fix requested: in `Apply`, refuse an agent for a plain template (`HouseholdTemplate.IsPlain(template) && IsAgentUser`),
log via `VerifyGateService.LogViolationAsync`, plus a regression test; `!MayOverrideDataGates` is the admin-only
alternative. `BoardsController.Create` also calls `ApplyAsync` but on a brand-new board with no gates, so it is safe.
Same family as [[review-gate-configuration-write-path-unprotected-taskmanager-task2]] and
[[taskmanager-deploy-gate-4767-review-r2-template-apply-and-merged-version-are-gate-inputs]] (template apply is a gate
input writer); the new twist is that the writer was a NEW MODE of a shared helper, added for a legitimate human use.

# Other review mechanics worth keeping

- Red develop: 74 red of 2904 on the branch. Instead of a 7-minute baseline of the full suite, built plain
  `origin/develop` in a detached worktree and ran only the 17 test classes that failed on the branch (54 s): 74 red,
  failing-name sets identical (`sed 's/ \[[0-9a-z ]*\]$//' | sort -u` then `comm`). Cheaper than a full baseline and
  just as conclusive for "nothing new on the branch".
- Own browser run: launch the built `TaskManager.Api.dll` with `ASPNETCORE_ENVIRONMENT=Development`,
  `ConnectionStrings__Default="Data Source=C:/.../scratch.db"` and `ASPNETCORE_URLS=http://<ip-address>:<free port>`
  (after `npx vite build` into `wwwroot`); the author's `scripts/verify-4823-household.py` then ran 22/22. Kill the
  server by the PID from `Get-NetTCPConnection -LocalPort`, not `$!`.
- The PR's `git diff <parent>...<head>` is huge because the branch merged develop after being stacked. The true
  incremental diff is `git diff <parent-pr-head> <last-author-commit-before-the-develop-merge>` (24 files, 1874 lines).
- Stacked PR verdict: even a perfect PR #496 cannot merge before PR #437 (task 4822), because squashing it would ship
  #437's unmerged access-control code under this task. So CHANGES REQUESTED -> todo for the fix; merge order stated in
  the PR comment and the task comment. Another task's PR was left alone.
- gh on this host: `GH_TOKEN` defaults to <ambient-account>; the <ci-account> token comes from
  `printf 'protocol=https\nhost=github.com\n\n' | git credential fill`. The author cannot "request changes" on its own
  PR (same account), so the review went in as a PR comment.

# Non-blocking findings

Two minor review notes (folder rename/move access checks and a tool header comment) were filed as follow-ups; details removed.

Related: [[taskmanager-4823-projects-phase3-adopted-dead-session-stacked-pr496-baseline-set-diff-plain-household-template-legacy-folders-hole]]
(the TODO session that wrote the plain branch), [[taskmanager-search-tasks-bracket-params-ignored-by-api-tasks-plus-agent-template-apply-403-4823]].
