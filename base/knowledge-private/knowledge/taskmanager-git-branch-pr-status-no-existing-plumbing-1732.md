---
title: TaskManager has zero existing plumbing for per-task/per-board branch or PR status
source: refinement session, task 1732
type: discovery
date_integrated: 2026-09-07
tags: [taskmanager, jengowork, github-integration, refinement]
relevance_to_jengo: TaskManager is Jengo's own dogfooded task tool; any future git-integration
  feature on it (branch status, PR status, "create PR" shortcuts) starts from the same gaps
  documented here, so this saves a repeat Explore pass.
---

# TaskManager git-integration gap map (as of 2026-09-07)

## Core Claims
1. `WorkItem` (`TaskManager.Api/Models/Entities.cs:222-260`) has no repo/branch/GitHub fields
   at all - no task-level git association exists.
2. `RepoWatch` (`Entities.cs:395-410`) is the only existing per-board git config, and it only
   stores a local repo path + baseline SHA to trigger commit-count-based "Refactor pass" tasks
   (`RepoWatchService.cs`). It has no concept of branches, remotes, or PRs.
3. `GitChurnService.cs` shells out to the local `git` binary (`rev-parse HEAD`, `rev-list
   --count`, `log --name-only`) for commit churn only - no branch listing, no ahead/behind
   comparison, no remote calls.
4. There is no GitHub API integration anywhere in the C# codebase (no Octokit, no
   `api.github.com` calls) and no GitHub PAT/credential configured in `appsettings.json`.
5. The shared task-detail UI is `frontend/src/TaskDetailPanel.tsx` (used by both
   `TaskEditor.tsx` and `BatchReview.tsx`) - any new git-status panel added there appears
   everywhere a task opens. It already has the `target="_blank" rel="noreferrer"`
   external-link pattern (~line 607) usable for a "Create PR" button with zero new pattern.

## Implications for Jengo
- Any git-branch/PR-status feature request on TaskManager is NOT a small bolt-on - it needs
  a genuine new subsystem (branch listing, ahead-of-develop diff, PR lookup), even though the
  frontend half is cheap (reuse `TaskDetailPanel.tsx`'s existing link pattern).
- Ahead-of-develop comparison never needs the GitHub API - it's answerable with a local `git`
  shell-out (mirrors `GitChurnService.cs`'s existing pattern: `git rev-list --left-right
  --count develop...branch`).
- PR listing DOES need either a new GitHub PAT (new vault credential + Octokit/HttpClient
  service) or shelling out to the already-authenticated `gh` CLI on the host. Since this repo
  already has a local-git-shell-out precedent and no GitHub-API precedent at all, reusing `gh`
  CLI avoids provisioning a new credential - worth proposing as the default unless the task
  is explicitly headed for a deployment where `gh` isn't available.
- No task-to-branch naming convention or field exists, so "show branches for THIS task"
  (vs. "show all branches for the board's repo") is a genuine, unresolved scope question for
  any future ticket in this space - it can't be settled by more code reading, only by asking.

## Connections to Existing Knowledge
[[taskmanager-task-reference-linking-reuses-existing-route-resolution-1523]] - a different
TaskManager reuse pattern (in-app task-to-task linking), same repo, same "check the obvious
place first" lesson: TaskManager already has more infrastructure than it looks like at a
glance, but this particular git-integration gap is real, not just undiscovered.

## Actionable Takeaways
Before speccing any future TaskManager task involving git/GitHub status, read this doc first
instead of re-running the same Explore pass - the gap map above (no fields, no API client, no
credential, no ahead-of-develop logic) hasn't changed unless a PR has since added it.
