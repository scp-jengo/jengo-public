---
title: taskmanager TODO-dispatch "testing failed: not deployed or not working" -> the code was already correct, the release step was the gap, and a TODO session should diagnose + ask, not self-deploy
source: JengoWork task 3750 (board 3), TODO dispatch 2026-09-23
type: pattern
date_integrated: 2026-09-23
tags: [taskmanager, jengowork, deploy, build-agent, release, human-gate, todo-dispatch]
relevance_to_jengo: 2nd confirmed instance of [[taskmanager-release-runbook-develop-to-main-plus-buildagent-ssh-maxstartups-redeploy-3757]]'s "main is the actual deploy line, develop is the PR trunk" gap - this time hit cold by a routine TODO dispatch (not an explicit deploy request), which is a different decision point.
---

# taskmanager TODO-dispatch hitting the develop/main deploy gap

## Core Claims
1. Task 3750's PR #148 was fully correct and merged into `develop` (08f6377); a prior session's own re-verification (`vitest 39/39`, clean build) was accurate. the owner then tested live and reported "testing failed: it appears that its either not deployed or not working" - a full day after the merge.
2. Root cause was NOT a code defect: `main` (what `TaskManagerScheduledDeploy`'s build agent actually watches, `DEPLOY_BRANCH='main'`) was exactly 1 commit behind `develop` because nobody ran the develop->main release merge after PR #148 landed. Confirmed live: the deployed JS bundle had zero occurrences of `navTasks`/"All tasks"/"Alle taken".
3. Unlike task 3757 (where the owner explicitly asked "can you do the deployment"), here the owner only reported the symptom ("testing failed... not deployed or not working") - not an explicit go-ahead to run a production release. A TODO-dispatch session hitting this should diagnose and post evidence, then route to `needs input` asking for the release go-ahead, rather than self-executing `develop -> main` + triggering the build agent.

## Key Concepts
- This is a **process gap** (nobody runs the release step on a schedule), not a code gap or a one-off bug - it will recur on every future taskmanager task unless the release is automated or someone institutes a routine post-merge release step.
- **Diagnosis-only vs. execute-the-fix** is genuinely a different call from the PR-ALREADY-MERGED SHORT-CIRCUIT's "operational step, do it yourself if you can" branch: a production deploy (stop app pool, extract, restart) is explicitly gated project-wide by "never redeploy without explicit permission" even when the action itself is well-documented, low-risk (here, a clean 1-commit fast-forward), and the human's own comment gestures at the same root cause. The gate cares about the *action* (touching the live server), not the confidence level of the diagnosis.

## Implications for Jengo
- When a TODO/testing-failed-after-merge task on taskmanager traces to "code correct on develop, not live" - always check `git log origin/main..origin/develop` before writing a single line of new code. If the described symptom is fully explained by a stale `main`, there is no code fix to write.
- Post the diagnosis with live proof (grep the deployed bundle for a string only the fix would add) and route to `needs input`, explicitly asking for the release go-ahead - do not infer permission from a "testing failed, probably not deployed" comment alone. Reserve self-executing the release for a comment that is unambiguously an instruction ("can you deploy this", "please ship it").
- If/when this recurs a 3rd time, the structural fix flagged in the 3757 runbook (point the build agent at `develop` directly via `TASKMANAGER_DEPLOY_BRANCH=develop`, or add a scheduled develop->main auto-release) stops being optional - raise it as its own proposal rather than re-diagnosing the same gap a third time.

## Connections to Existing Knowledge
- [[taskmanager-release-runbook-develop-to-main-plus-buildagent-ssh-maxstartups-redeploy-3757]] - the actual release steps and the SSH MaxStartups trap, for whoever executes the release once approved.
- [[taskmanager-develop-is-trunk-not-main-despite-task-technical-notes-1008]] - the adjacent PR-base-branch version of "develop is trunk, main is not what it looks like".

## Actionable Takeaways
- Cheap diagnostic for "testing failed, not deployed?" on taskmanager: `git log origin/main..origin/develop --oneline` (what's pending release) + grep the live bundle for a string the fix introduces. Both together are conclusive in under a minute, no server access needed.
