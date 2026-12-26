---
title: Stale automatic fire retry slid an accepted task back to execute backlog and re-dispatched a TODO agent (task 5621)
source: JengoWork task 5621 TODO dispatch, 2026-10-19
type: discovery
date_integrated: 2026-10-19
tags: [taskmanager, jengowork, fire-retry, misfire, duplicate-pr, lane-transitions, human-input]
relevance_to_jengo: A TODO dispatch can arrive for work that is already merged AND human-accepted; the right move is verify, close the duplicate, and park the task for a human, not implement.
---

# What happened

Task 5621 (task blockers add/remove) was fully shipped by PR #485 (merged 2026-10-17, approved
by the owner) and carried `human_acceptance = tested_accepted`. Two days later the dispatch
context read "Transition: acceptance -> execute backlog, moved by Automatic fire retry
(task 5524)". The cause: an earlier handler fire for the automated `todo` lane had failed 5
times (file-overlap refusal with another active session), and the retry mechanism replayed
that stale fire after the task had long moved on. The replay moved the task BACKWARD from
acceptance to `execute backlog` (an automated intake lane) and dispatched a TODO agent.

The backward-transition gate shipped by task 5459 (#484) did not stop it: the retry path
moves the task itself, not through the gated API route.

# Why the usual short-circuits did not fit

- TERMINAL-STATUS MISFIRE says "do not change status" - but the status had ALREADY regressed
  to a lane that re-queues, so doing nothing re-arms the loop.
- `PUT status=acceptance` from `execute backlog` is refused: "transition ... is not in the
  allowed transitions configured for this lane" (HTTP 200 with an `err` body). From
  `execute backlog` the allowed targets are only blocked / execute input / execute approval /
  execute ready (read them from GET /api/boards/{id}/swimlanes -> allowedTransitions).
  Walking forward lane by lane would re-trigger review, testing and deploy automations on
  merged work.
- What worked: park in `execute input` (human-input lane, not automated) with a
  `**What I need from you:**` comment first (task 5426 gate), then assign the human who must
  act (the server posts a [HUMAN-INPUT] nag when the agent is unassigned on a human lane).
  Assignee id 1 = the owner (info@), 2 = Jengo.

# Duplicate-PR detail

An earlier TODO session had opened draft PR #481 (parallel implementation: blocker-tools.js +
BlockersPanel) on branch `feature/5621-task-blockers-add-remove`, while a different session /
human-directed run merged PR #485 from `feat/5621-task-blockers` (dependency-tools.js +
BlockersSection). Two branch-name spellings, same task: a `gh pr list --search 5621 --state all`
finds both; `--state open` alone shows only the stale draft and would have suggested "resume
the draft". Merging #481 would have duplicated the MCP tools and the panel section. Closed it
as superseded (branch left in place).

# Verification recipe used (no code written)

Throwaway worktree on origin/develop: `dotnet build --no-incremental`, then
`--filter BlockerLinksV2ApiTests|PlanBlockedLaneApiTests`; vitest on SubtasksPanel and
TaskDetailPanel; `node --test mcp-server/test/dependency-tools.test.mjs`. Red tests that are NOT
this task's: 4 PlanBlockedLaneApiTests (lane id off by 4 after move to todo; red at the commit
before #485 too) and 6 TaskDetailPanel quick-lane-action tests (task 5440 area). A baseline run
in a second worktree whose `npm ci` was still running gave 177 bogus failures - never run
vitest while another npm ci is writing node_modules for that tree.

# Side observation

~100 sibling worktrees (including this task's own, with uncommitted test additions) vanished
from `git worktree list` during the session, removed by an unknown actor (same family as the
disk-audit cleanup in memory). Unpushed work in a worktree is not safe on this host.

# Follow-up for the retry mechanism

The retry of a failed fire should check that the task is still in the lane the fire was
for (or at least not further along / human-accepted) before moving it. Not filed as a task by
this session; mentioned on the 5621 comment for the owner.
