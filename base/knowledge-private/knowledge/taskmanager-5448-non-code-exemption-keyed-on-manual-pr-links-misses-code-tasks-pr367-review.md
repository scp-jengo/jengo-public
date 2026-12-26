---
title: taskmanager 5448 (PR #367) review - "non-code = no PR link" is keyed on a table that only holds manually pasted PR URLs; the PR also broke 4 tests it never ran
source: JengoWork task 5448 (board 3), REVIEW dispatch 2026-10-14, PR <github-org>/taskmanager#367 (bundles 5415, 5438, 5448, 4599)
type: review-finding
date_integrated: 2026-10-14
tags: [taskmanager, review, dod-gate, merged-in-version, classification, bundled-pr, tests]
relevance_to_jengo: any gate that decides "is this a code task" from `WorkItemGitHubReferences` mislabels most code tasks; and a bundled multi-task PR with zero test-file changes is a strong prior that the suite was never run.
---

# 5448 / PR #367 - what the review found

## Facts (verified 2026-10-14)
- `WorkItemGitHubReferences` (Entities.cs `WorkItemGitHubReference`, task 3729) holds ONLY PR/file URLs somebody pasted by hand (UI or `add_github_reference`). PRs found by task id (`MergedVersionService.FindMergeCommitAsync` auto-discovery, `GitHubController.GetTaskGitHub` branch/PR search) never land in it.
- PR #367 classified a task as non-code when that table has no `pr` row (`VerifyGateService.CollectChecklistGateViolationsAsync` + `EvaluateDodStateAsync`), so the HasMergedVersion DoD item auto-passes for every code task whose PR was never pasted. Live board 3, ids 5380-5560: of 9 tasks with a recorded `merged_in_version`, 6 had no manual link; 5533 and 5431 are code tasks with merged PRs and no manual link.
- The spec default for the new classification is `code`; non-code means "no linked PR AND no branch ref". The PR shipped no `task_type` field and no board setting.
- The merged-in-version fill (`MergedVersionService.FillAsync`) sets neither `MergedInVersion` nor `MergedInSha` when the commit-count lookup fails, so the spec's "fall back to the SHA" is not met (the owner asked for this to be verified or filed as a bug).
- Full suite on the PR head: 4 failed / 2084 passed (2088); the same 4 pass on develop (758d56d). Two were lane-count asserts (23 -> 25: DeployPipelineTemplateApiTests:127, BoardsApiTests:363), two encoded the old DoD behaviour (DodGateApiTests:374, TestingAcceptanceSeparationApiTests:669-686). The PR changed no test file.

## Takeaways
- Before accepting a "has a linked X" test as a classification, find out what POPULATES the table: a manual-link table is a human-habit signal, not a ground-truth one. Compare it against the auto-discovery path the same service already uses; fail closed (unknown = code) when only the weak signal is available.
- When a PR changes documented behaviour and its diff has zero test-file changes, run the whole suite before reading further: existing tests usually encode the old behaviour and the PR author never saw them fail. Confirm each failure is new by running just those tests on a clean develop worktree.
- A PR that bundles several tasks blocks all of them with one failing test; post the full finding list ON the PR so one fix round serves every task, and keep the per-task ClickUp comment short.
- Sample live data cheaply before judging a heuristic: `GET /api/items/{id}/github` for ~100 task ids took one minute and replaced a guess with a count.

Related: [[taskmanager-merged-in-version-4599-build-number-via-merge-base-refined]]
