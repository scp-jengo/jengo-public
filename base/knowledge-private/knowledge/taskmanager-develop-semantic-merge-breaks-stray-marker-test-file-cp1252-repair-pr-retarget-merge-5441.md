---
title: TaskManager develop can be red from semantic merges (not conflicts) - how to verify around it, repair a mojibaked test file exactly, and why retargeting a bundled PR can merge it
source: JengoWork task 5441 (TaskManager board 3), TODO dispatch 2026-10-15, PR <github-org>/taskmanager #380
type: pattern
date_integrated: 2026-10-15
tags: [taskmanager, develop, merge, compile-break, mojibake, cp1252, bom, vitest, pr-retarget, scratch-instance]
relevance_to_jengo: Before trusting "develop baseline" numbers on this repo, build and parse develop itself; and a CHANGES REQUESTED fix round must re-check whether the PR it was reviewed on has already been merged.
---

# What happened

Task 5441 (Plan header "Add to sprint" shortcut) came back as a fix round on PR #378. Three things were not
what the review comment said.

## 1. The PR was merged minutes after I retargeted it

The review asked "retarget #378 from main to develop". I did (`gh pr edit 378 --base develop`) and carried on
(8 minutes of `npm ci`). By the time I fetched again, another session had merged #378 (squash, a5ec0ed) with
only the badge half. My worktree was on a dead branch.

Rule: in a fix round, `gh pr view <N> --json state` BEFORE every push, not only at Step 0, and after any
retarget treat the PR as merged-in-waiting. If it merged: new branch from `origin/develop`, new PR for the
remainder (done here: #380), and say in the comment why it is a new PR.

## 2. develop itself did not build or parse (semantic merges, git saw no conflict)

Found only because the task needed tests and a scratch backend:
- `TaskDetailPanel.test.tsx`: a stray `>>>>>>> origin/develop` as the last line -> vitest PARSE_ERROR, whole
  file "no tests". The review's "19 failing on develop" baseline was therefore not a baseline at all.
- Same file: BOM + every non-ASCII char in cp1252 mojibake (from #365), `planBlock` mock and `PlanBlockInfo`
  import lost in the #367 merge.
- `WorkItemsController.cs`: record closed with `);` mid-parameter list (two PRs both edited its tail).
- `reviewExitViolation` declared twice in `TasksController.cs` + `ClickUpV2Controller.cs`: #367 and #373 both
  implemented the task 4599 review-exit gate, different services, same variable name. Not mine to pick one.
- `TaskFilterBar.tsx:233` (`saved` undefined) and `HumanAttentionView.tsx` tsc errors, 21 red tests.
Filed as task 5588. Lesson: with ~20 open PRs editing the same hot files, `git merge` success proves nothing;
run `dotnet build` and `vitest run <file>` on the merged tree before believing any "baseline".

## 3. Exact repair of a cp1252-mojibaked source file

`text.encode('cp1252').decode('utf-8')` on the BOM-stripped text reversed it exactly (the diff against develop
was only the 33 lines that had non-ASCII, +BOM line, +marker line). Check first that the set of non-ASCII
chars is only the mojibake alphabet (a-circumflex, dagger, euro, etc.); if a char is not encodable in cp1252
the round trip raises, and then do it per line. Same recovery family as
jengowork-cp1252-mojibake-recovery-plus-jengo-cloud-workspace-instruction-reuse-3435.md.

# Verifying a frontend change when develop's backend does not compile

Apply the minimum compile fixes in the working tree ONLY (rename the second variable, add the comma), build,
run the scratch instance (`ASPNETCORE_ENVIRONMENT=Development`, `ConnectionStrings__Default=Data Source=...`,
Start-Process -PassThru to capture the PID, `Stop-Process -Id`), run the Playwright script, then
`git checkout -- TaskManager.Api` so the fixes never ride in the PR. State all of this in the PR.

# Small API facts met on the way (board 3)

- v2 status PUT `todo -> review` is refused ("not in the allowed transitions configured for this lane") although
  the native transition list shows review. Path that works: `todo -> busy`, post the comment, `busy -> review`
  with `implementation_confidence` in the same PUT; the comment gate wants a comment written AFTER the busy move
  ("a comment written by someone else does not count").
- `POST /api/v2/list/3/task` without scores is a 422 (gate `scores`) unless `"status":"backlog"` is sent.
- A Bash heredoc that contains an odd number of single quotes aborts the whole call (unexpected EOF) before any
  command runs; write big test chunks with the Write tool and append them with a script.
- Playwright `inner_text()` applies CSS `text-transform`, so a lowercase i18n string rendered with
  `text-transform: capitalize` reads "Planning" in browser checks but "planning" in jsdom `textContent`.
