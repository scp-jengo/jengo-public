---
title: taskmanager 4599 - "store the merged-in version on the task" refined; version = commit count reachable from a develop commit, build agent derives it via merge-base because it deploys main
source: JengoWork task 4599 (board 3), BACKLOG refinement 2026-09-30
type: design-decision
date_integrated: 2026-09-30
tags: [taskmanager, jengowork, versioning, deploy-drift, build-agent, refinement]
relevance_to_jengo: closes the structural gap behind the 5+ "merged but not live" rounds on taskmanager (see [[taskmanager-develop-is-trunk-main-is-stale-deploy-line-reconciled-1135]] and [[taskmanager-todo-dispatch-testing-failed-not-deployed-3750]]) - if implemented, "is it deployed?" becomes a number comparison instead of git archaeology.
---

# taskmanager 4599 - merged-in version on tasks

## Facts found (verified on origin/develop, 2026-09-30)
- TaskManager has NO version anywhere: no `/api/version`, `package.json` is a constant `1.0.0`, csproj has no Version, git tags (`v1.0.0`..`v1.2.0`) are manual and stale (`git describe` = `v1.1.1-189-g...`).
- The only deploy trace is `deploy-marker.json` (git_sha) written by `scripts/server/build-agent.py` into the app dir on the server - not served over HTTP.
- `build-agent.py` deploys `main` (`DEPLOY_BRANCH` default), while its README and the task text say "develop". PRs are squash-merged to `develop`; `main` only advances by manual release merges. So "merged to develop" never implies "live".
- Moving a task into testing happens on THREE code paths: `WorkItemsController` (native), `ClickUpV2Controller` (what agents use), `TasksController` (batch review). Any per-transition behaviour must be wired into all three (same lesson as [[taskmanager-4361-canonical-service-claim-grep-all-mutation-sites]]).
- Score-style nullable task fields are wired through: `WorkItem`, self-heal in `Program.cs`, the three controllers, `mcp-server/index.js`, `frontend/src/api.ts`. A new field follows the same checklist.

## Design chosen in the spec
- Version = `git rev-list --count <develop commit>` (a plain build number). It equals the total GitHub's `commits?sha=` list reports, so the server can compute it for a PR's `merge_commit_sha` without a git checkout; git tags are too coarse to answer "is it live".
- The build agent deploys `main`, so it uses `git merge-base HEAD origin/develop` as the commit to count (the newest develop commit that main contains). Works for a `DEPLOY_BRANCH=develop` deploy too (merge-base = HEAD).
- Store the merge sha next to the number: the number is only exact while develop history is linear (squash merges), the sha allows an exact `merge-base --is-ancestor` check when in doubt.
- Field is free text so other boards can store their own scheme; the running-vs-task comparison is only built for TaskManager itself.

## Takeaways
- For any "did it ship?" feature, first ask what the DEPLOY line is (here main) and derive the comparable number from the commit the deploy line contains, not from the branch PRs merge into.
- A refinement that adds a per-transition side effect must list all transition paths in Technical notes; grep `LaneKinds.Testing` to find them.
