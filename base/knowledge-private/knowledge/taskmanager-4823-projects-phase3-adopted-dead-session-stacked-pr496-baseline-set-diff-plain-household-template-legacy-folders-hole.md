---
title: TaskManager 4823 Projects phase 3 - adopted a dead session's finished stacked PR #496, proved no regression by diffing failing-test sets against plain develop, plain Household template must be authoritative, legacy /api/folders let anyone touch a private Project's folders
source: JengoWork task 4823 (board 3), TODO session 2026-10-17, PR <github-org>/taskmanager#496 (stacked on PR #437 = task 4822)
type: pattern
date_integrated: 2026-10-17
tags: [taskmanager, projects, stacked-pr, adopted-wip, baseline-diff, vitest, dotnet-test, diff3, household-template, board-84, advance-hold, node-modules-junction]
relevance_to_jengo: a "todo" dispatch can land on a task whose previous session finished 90% of the work and died with a draft PR that says "not verified yet" - the job is verify and close the gaps, not rebuild; and a red full suite is only meaningful as a set difference against plain develop
---

# What was there when this session started

- Task 4823 (Projects phase 3: Project API + MCP tools + duplicate-free All Tasks Project filter + Household template + board 84 setup). History: blocked twice on 4822 not being merged, steward split `search_tasks` filters out to task 5673 (merged, PR #486), the owner approved the intent hold (68) and answered B on 4821.
- A previous session (run-5f0694040ce3) opened draft PR #496 and pushed FOUR real commits between 19:19 and 19:45 UTC (backend routes, MCP tools, All Tasks filter, a Playwright script), then died. Worktree `C:/projects/taskmanager-4823` was clean and in sync with origin; the PR body still said WIP and AGENT_PROGRESS said "not verified yet". No ClickUp comment since the "Started" one. `git worktree list | grep 4823` found it at once; nothing needed rebuilding.
- The branch is STACKED on the unmerged parent PR #437 (task 4822). Check first: `gh pr view 437 --json headRefOid` equalled the branch's merge base (fc0f656), so the parent had not moved and only `git merge origin/develop` into the stacked branch was needed (never touch the parent's branch). The PR base stays develop; the diff shows the parent's commits until #437 merges - say so loudly in the PR body and tell the reviewer the merge order.

# Verification that made "74 red tests" a non-event

Full suites were red (backend 74 of 2904, frontend 272 of 1190). Not chased individually. Instead:
1. `git worktree add C:/projects/<repo>-<id>-devbase origin/develop --detach`, run the same full suites there (backend 4m40s: 75 red of 2873; frontend 272 red).
2. Backend: `grep -E "^\s+Failed " | sed 's/ \[[0-9a-z ]*\]$//' | sort -u` on both outputs, `comm -13` / `comm -23`. Result: nothing red on the branch that is not red on develop (develop had one extra, flaky).
3. Vitest: the failing lines carry durations (`× name 19ms`), so a plain `comm` shows hundreds of false differences - strip `s/ [0-9]+ms$//` first, then `diff` (it was identical).
4. `tsc -b` (part of `npm run build`) fails on develop too: 25 errors, all in `TaskEditor.test.tsx` (a lane component now requires `boardPublicId`); the branch does not touch that file or component. `vite build` alone is clean. Report it, do not "fix" it in an unrelated PR.
- Gotcha: the baseline worktree had no `node_modules`; I junctioned the other worktree's (`cmd /c mklink /J`). Remove the junction with `cmd /c rmdir <junction>` BEFORE `git worktree remove --force`, then confirm the real `node_modules` still exists - otherwise the removal can walk into the target.
- Gotcha: `vault-api.py` / `python C:\path\...` inside the Bash tool needs forward slashes (`python C:/projects/.../vault-api.py get taskmanager`); with backslashes the key came back empty and the first curl returned nothing, which looks like an API outage.

# Merge conflict resolution in this repo (diff3)

The repo writes diff3 style conflicts: `<<<<<<< HEAD` / `||||||| <base sha>` / `=======` / `>>>>>>> origin/develop`. A "keep both sides" script must DROP the base section between `|||||||` and `=======`; mine did, with a regex that makes the base group optional. Conflicts were the usual three (the `Program.cs` template seeds, two registration spots in `mcp-server/index.js`, `AGENT_PROGRESS.md` tail) - all additive, keep both. `AGENT_PROGRESS.md` on develop already contains SIX stray `|||||||` lines from older bad merges; they are not yours, leave them (same as the 4454 note).

# Design findings worth keeping

- **A plain template must be authoritative.** Applying a normal template to an existing board keeps a matched lane's kind and leaves the board's gate configuration alone. Board 84 is a software board (live: 18 lanes, lower-case `done` lane with kind done, Definition of Ready/Done rows asking for review/test confidence and a human acceptance), so applying "Household" the normal way would keep asking a family to-do list for scores. `SwimlaneTemplateApplier` now treats the Household template as plain: matched lanes take the template's kind/type/phase, DoR/DoD rows and lane policies are removed; other templates behave as before. Test: `ProjectsPhase3ApiTests.HouseholdTemplate_appliedToAnExistingSoftwareBoard...`. Agents still cannot apply a template (403, tasks 4677/4767) - an admin does it in the UI after deploy.
- **Legacy `/api/folders` was a hole.** `PUT`/`DELETE /api/folders/{id}` only checked "internal user", so any internal user could rename or delete a private Project's folder by guessing its small-integer id, and scoped keys could write. Phase 3 answers 404 for a folder of a Project the caller cannot see (never 403, ids must not be probeable) and refuses scoped keys (`CanTouchFolderAsync`). When adding a Project-shaped API next to an old flat one, audit the old one for the same rule.
- `GET /api/projects/{id}/members` answered 500 since phase 1: `OrderBy` on a constructor projection (`new MemberDto(...)`) does not translate in EF Core/SQLite. Order on the entity columns, build the DTO after `ToListAsync`.
- The Project filter is a subquery of DISTINCT board ids (`BoardId IN (SELECT DISTINCT BoardId FROM ProjectBoards ...)`), never a join: a board placed in two selected Projects (home + linked) is one id, so tasks and counts appear once. The caller's board access is applied in the same query, so a placement never reveals a board.
- Live state read before finishing (read-only GET): board 84 has `agiMonitored=false`, project 1 (default a client project), 18 software lanes; no household Project exists. I did NOT create the Project or move the board on the live site: the privacy/access steps are the owner's and the deployed build has no Household template yet.

# Finishing on board 3 (precedents confirmed again)

`PUT {implementation_confidence, status: review}` from `todo` -> 403 "transition from 'todo' to 'review' is not in the allowed transitions" (the score still stored); `todo -> busy` works; `busy -> review` -> 403 hold (honest score 72 < 80, task 5265). Parked on `feedback` with one comment led by `**What I need from you:** ...` (approve/reject the hold), score NOT raised (see [[taskmanager-5374-editor-lane-fixed-at-open-empty-lane-pane-pr321-and-advance-hold-blocks-busy-to-review]], [[taskmanager-advance-hold-5265-403s-agent-forward-move-review-loops-until-human-clears-watchdog-4454]]). Striking a bullet in the task description (task 5673 took over the search_tasks bullet, the owner asked for it) via `PUT description` with ASCII only left `refinement_status` and status untouched.

# Reuse

When a todo dispatch finds a finished-but-unverified branch: (1) `git worktree list | grep <id>`, status and log, tail AGENT_PROGRESS; (2) check the parent PR head against the merge base; (3) merge develop, resolve diff3 additively; (4) baseline worktree + set-diff of failing tests; (5) run the author's own browser script; (6) PR body with real numbers, ready, comment, score, `busy` hop. Related: [[taskmanager-projects-root-entity-4821-no-project-entity-admin-override-defeats-private-board]].
