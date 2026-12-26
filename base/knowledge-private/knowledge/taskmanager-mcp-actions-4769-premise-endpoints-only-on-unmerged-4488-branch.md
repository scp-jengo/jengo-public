---
title: Ticket says "task N added endpoint X" but X exists only on N's unmerged branch (TaskManager 4769 / 4488)
source: JengoWork task 4769 backlog refinement, 2026-10-02
type: discovery
date_integrated: 2026-10-02
tags: [refinement, premise-check, hard-predecessors, taskmanager, mcp, git-grep]
relevance_to_jengo: A follow-up ticket's Context paragraph can describe a predecessor as shipped when it is still a PR in review. Refining it as if the API existed bakes a false premise into the spec.
---

# "Task N added X" is a claim about a branch, not about develop

## Core Claims
1. 4769 (MCP tools for workflow actions) said "Task 4488 added GET/POST /api/items/{id}/actions". On `origin/develop` neither route existed; both lived only on `feature/4488-action-zones` (PR #250, ready for review, not merged). 4488 was `todo` when the refinement started and `review` twenty minutes later.
2. The check that settled it took two commands: `git grep -n "items/{id:int}/actions" origin/develop -- '*.cs'` (no hit) and `git log --all --grep="<id>"` / `git branch -a | grep <id>` (finds the branch).
3. A merged-or-not predecessor is sequencing, not a the owner decision: spec stays `refined`, with a `HARD PREDECESSOR` first Done-when checkbox and a "live round trip waits for N" line in How to test.
4. Read the endpoint contract from the predecessor branch with `git show origin/<branch>:<path>` and tell the implementer to re-check it against merged code, because review can still change request/response shapes.

## Mechanism / traps hit
- The local `C:\projects\taskmanager` checkout was on stale `main` with no `mcp-server/` and no `docs/mcp-parity.md`. Use `git show origin/develop:<path>` and `git grep ... origin/develop`, not the working tree, and never edit that checkout.
- `gh pr view` failed for both vaulted accounts (401/unresolvable repo), so PR state came from the predecessor's own ClickUp comment trail plus `git merge-base --is-ancestor <branch-tip> origin/develop` (false = unmerged).
- Spec detail worth keeping: the MCP `api()` helper already relays 403 `{error}` and 422 `{gate, reason}` but drops the `targets` array on the server's 400 "several destinations" reply, so the new tool must surface lane ids itself. Its 422 hint names `comment_on_task`, wrong for a tool that takes `comment` directly.
- JengoWork description cap is 2485 chars; a full six-section spec with a dense Done-when list needed four trims. Measure with `len()` before the PUT, not after.

## Connections to Existing Knowledge
- `advisory-task-must-verify-premise-against-git-not-clickup-status-869etvab8.md` (same rule, different trigger: there a status lied, here the ticket prose did).
- `refinement-selfcorrect-needs-input-vs-hard-predecessors-check-precedent-first.md` (predecessor chain alone is not `needs input`).
- `taskmanager-4488-*` notes (the endpoints themselves; agents get a filtered action list).

## Actionable Takeaways
When a ticket's Context names a sibling task as having "added" an API, grep the default branch for the route before writing Done-when. If it is branch-only, name the PR as HARD PREDECESSOR and say so in the comment.
