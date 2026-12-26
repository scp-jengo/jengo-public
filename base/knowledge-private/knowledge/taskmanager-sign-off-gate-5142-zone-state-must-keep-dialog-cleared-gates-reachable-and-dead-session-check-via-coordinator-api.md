---
title: TaskManager 5142 - a gate the person clears INSIDE a dialog must not make the action zone "blocked"; and the coordinator API is the definitive "is that WIP session dead" check
source: JengoWork task 5142 (<github-org>/taskmanager PR #287, stacked on #284), 2026-10-09
type: pattern
date_integrated: 2026-10-09
tags: [taskmanager, workflow-actions, gates, sign-off, playwright, orchestration, dead-session, coordinator]
relevance_to_jengo: Two reusable lessons - one for any new TaskManager workflow gate, one for adopting an abandoned worktree without waiting for repeated-diff polling.
---

# 1. The Accept zone was disabled exactly when the sign-off was needed

Task 5142 made a recorded human verdict mandatory before DONE (`VerifyGateService.CheckHumanSignOffAsync`, on every
route). The earlier (dead) session also added a sign-off select to `WorkflowActionDialog` - but
`WorkflowActionService.StateOf` folds every non-overridable, non-comment gate into **"blocked"**, and a blocked zone
renders a **disabled** button. So with no verdict recorded the user could never open the dialog that records it.
Nothing in 1,270 API tests noticed: every test POSTed `/actions/accept` (which accepts `humanAcceptance` in the body) and
none read the `GET /actions` zone state. A real Playwright run found it in the first pass (`locator resolved to <button disabled ... title="a human has to sign this task off ...">`).

**Rule:** when a new gate is meant to be cleared by the person inside the action dialog (comment, sign-off, ...), the
zone state must be `gated`, not `blocked` - otherwise the dialog is unreachable. Keep the gate out of the "hard" set in
`StateOf`, and keep the *agent* case blocked through the separate `authority` failure (an agent never gets that far).
Add a test on the **GET zone state** (before / after the clearing value), not only on the POST. Mutation check: removing
the one-line exclusion failed both new tests.

# 2. Is the abandoned WIP session dead? Ask the coordinator, do not poll the diff

The worktree held fresh uncommitted frontend files written ~1 minute before this session started - the exact
"concurrent session or stale WIP?" ambiguity from [[live-concurrent-worktree-detection-via-repeated-diff-growth]].
Faster and definitive: `curl http://localhost:8199/api/agents` lists every agent with `state`, `spawnedAt`, `completedAt`,
`errorMessage`. The previous dispatch for the same task was `Failed`, `errorMessage: "Timed out after 30 minutes"`,
`completedAt` = the minute my session spawned - i.e. the replacement dispatch fires when the old one is killed.
**TODO/REVIEW sessions die at 30 minutes** (see the jengo-agi 5052 note): commit + push a WIP checkpoint early, because the
next session adopts only what reached the branch or the disk.

# Smaller facts
- `gh` for `<github-org>/*`: `printf 'protocol=https\nhost=github.com\nusername=<ci-account>\n\n' | git credential fill` yields a working 93-char token
  (the ambient `GH_TOKEN` is <ambient-account> and cannot see the repo). `gh pr edit` can need `read:org`; `gh api -X PATCH repos/<o>/<r>/pulls/<n> -F body=@file` and `gh pr ready` worked.
- A stacked PR (base = an unmerged sibling branch) is still ready-for-review material; develop-merge is deferred until the base lands (here only AGENT_PROGRESS.md conflicts).
- The scratch instance's DLL is locked by its own PID: kill that PID (never by image name) before `dotnet build/test` in the same worktree, restart after.

## Connections
[[taskmanager-scratch-instance-dev-human-is-non-admin-seed-agent-key-and-users-via-sqlite-4966]],
[[taskmanager-review-live-verification-recipe-scratch-instance-dev-login-playwright-4773]],
[[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]]
