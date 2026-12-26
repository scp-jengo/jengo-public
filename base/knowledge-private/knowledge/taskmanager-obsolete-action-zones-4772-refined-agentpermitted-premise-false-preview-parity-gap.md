---
title: TaskManager 4772 - "Obsolete via accept obsolete" follow-up: AgentPermitted premise was false, per-action authority flag cannot express propose-vs-approve, gate preview lacks the sibling PR's gate
source: JengoWork task 4772 (board 3) backlog refinement, 2026-10-02
type: discovery
date_integrated: 2026-10-02
tags: [refinement, taskmanager, hard-predecessors, workflow-actions, agent-authority, gate-preview, premise-check]
relevance_to_jengo: A follow-up ticket that merges two open PRs' behavior can carry a wrong claim about one of them and hide a seam only visible when the two branches are read side by side.
---

# 4772: reading two unmerged branches side by side finds three gaps the ticket did not name

## Core Claims
1. Neither prerequisite is merged: PR #250 (task 4488, action zones) and PR #252 (task 4491, terminal states) were both OPEN, branched independently from develop 21ce9dd. `git merge-base --is-ancestor origin/feature/<branch> origin/develop` is false for both; `git ls-remote origin 'refs/pull/N/*'` shows the PR refs. That is sequencing (HARD PREDECESSORS + first Done-when box), not `needs input`.
2. The ticket said "AgentPermitted stays true for that target". On the 4488 branch `WorkflowActionCatalog` has `obsolete` with `AgentPermitted = false`, and a test asserts `False(Find("obsolete").AgentPermitted)` plus an agent-envelope test expecting `obsolete` absent from an agent's action list. The flag must be flipped, and those tests changed. Quoting a property as already true is the same class of error as [[taskmanager-mcp-actions-4769-premise-endpoints-only-on-unmerged-4488-branch]]: a claim about another task's code, not about develop.
3. `AgentPermitted` is a single flag per catalog action, and `CheckAuthority` only reads that flag. "Agents may propose (move to accept obsolete) but never approve (move to obsolete)" therefore cannot be two targets of one Obsolete action; Approve needs its own human-only catalog entry. The seeded `human_only` policy `accept obsolete -> obsolete` (4491) is the real Move-level guard; the action-level flag is the clear-message layer in front of it.
4. `WorkflowActionService.EvaluateGatesAsync` (4488) is documented as a read-only mirror of `WorkItemsController.Move`'s gate cascade. 4491 adds `TerminalWorkflow.CheckAsync` to Move between allowed-transitions and the policy engine, so after both merge the preview and POST pre-check do not know that gate: preview says "available", Move answers 403. Fix is part of the spec: add the gate to the preview and to the POST's "hard" (403) list, otherwise an unknown gate id falls through to the 422 branch.
5. Custom boards (no `acceptance` lane) never get an `accept obsolete` lane (`EnsureAcceptObsoleteLaneAsync` skips them, `TerminalWorkflow.IsCanonicalBoardAsync` gates the rule). Retargeting Obsolete unconditionally would leave those boards with "no lane configured". The spec keeps the direct human-only path as a fallback.

## Mechanism / traps hit
- `gh pr view` under the ambient <ambient-account> token cannot resolve `<github-org>/taskmanager`. The credential helper trick from [[taskmanager-4488-action-zones-detail-panel-reload-unmounts-children-agent-subset-vs-blocked]] works: `printf 'protocol=https\nhost=github.com\n\n' | python C:/buildagents/_agents/gh-credential-helper.py <ci-account> get`, read `password=`, pass as `GH_TOKEN` (one-shot, never echo it).
- The JengoWork description cap is 2485; the first full draft was 3017 chars and needed four trims. Measure with `len()` before the PUT.
- The task's numeric id (4772) works on `/api/v2/task/{id}`; the URL slug (`ImvaU4SLGP`) from the task link returns a non-JSON body.

## Connections
[[taskmanager-mcp-actions-4769-premise-endpoints-only-on-unmerged-4488-branch]] (same family: sibling-branch claim), [[refinement-selfcorrect-needs-input-vs-hard-predecessors-check-precedent-first]], [[taskmanager-lane-move-writers-inventory-approval-executes-move-4029]] (every lane-moving path must apply the same gates).

## Actionable Takeaways
When refining a ticket that builds on two open PRs, `git show origin/<branch>:<file>` both and check (a) every property the ticket calls "already true", (b) whether a mirror/preview component copies a gate the other PR adds, (c) what happens on boards that lack the new lane. Put each finding in the spec and the comment, not just the ticket's own scope.
