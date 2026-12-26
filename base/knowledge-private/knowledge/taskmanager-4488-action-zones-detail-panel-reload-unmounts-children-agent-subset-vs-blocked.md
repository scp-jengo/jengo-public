---
title: taskmanager 4488 - workflow action zones; TaskDetailPanel reload unmounts its children, and "agents only receive the permitted subset" means filter, not "blocked"
source: JengoWork task 4488 (board 3), TODO implementation 2026-10-02, PR <github-org>/taskmanager#250
type: pattern
date_integrated: 2026-10-02
tags: [taskmanager, jengowork, react, task-detail-panel, workflow-gates, agent-authority, verification]
relevance_to_jengo: any future child component inside TaskDetailPanel that shows "what just happened" will silently show nothing unless its state lives in the panel; and the action-zone API contract (what an agent is offered) is now a deliberate server-side choice.
---

# Action zones (4488): two things worth remembering

## 1. TaskDetailPanel reload = unmount of every child

`TaskDetailPanel.tsx` re-reads the task in an effect keyed on `[itemId, detailRefresh]` and the
very first thing that effect does is `setDetail(null)`. Everything rendered under `detail &&`
(the whole body, including `WorkflowActionZones`) unmounts and remounts when the new detail
arrives. Consequence: **a child's own `useState` cannot carry an outcome across a reload.**
The first version of the zones kept a `notice` ("Moved to soon") locally and called
`onInvoked()` -> `setDetailRefresh(r => r + 1)`; the notice never appeared. Unit tests (which
render the child alone) were green; only the real browser run (Playwright against the real
panel) showed it.

Fix: the host owns the state (`actionNotice` in the panel, passed down as a prop,
`onInvoked(message)` hands the text up). Clear it in the existing `[itemId]`-only effect, NOT in
the `[itemId, detailRefresh]` one (that would wipe it on the very reload it is meant to survive).

Rule: in this panel, anything that must survive "do X, then reload the task" lives in
TaskDetailPanel. Component tests of the child alone cannot catch this - drive the real panel.

## 2. "Agents only receive the subset permitted by their envelope" = filter the response

First draft returned every action to agents with a `blocked` + `authority` failure. The AC
reads as a subset, so the server now omits human-only actions (Schedule, Plan, Accept,
Obsolete) and out-of-envelope backward destinations (agents may only reconsider to
"needs input"/"backlog") from `GET /api/items/{id}/actions` for agent actors. Humans still get
all eight, with blocked ones explained (the "explain, never hide" AC is a UI-for-humans rule).
Enforcement stays on the POST (`CheckAuthority` -> 403 + `LogViolationAsync`); omitting is
presentation, never the guard - a test posts to a hidden action and expects 403 + a violation row.

## Smaller facts

- The action endpoint delegates to `Move`, so overrides reuse `VerifyGateService.LogOverride`
  (a `gate-override` activity row + an `overridden-by-admin:` violation row). Refusals the
  action endpoint makes BEFORE calling Move (to avoid posting a comment for a doomed move) must
  call `LogViolationAsync` themselves or the blocked attempt leaves no audit trail.
- Agent status path on board 3 is `todo -> busy -> review` (a direct `todo -> review` PUT is a
  403 "not in the allowed transitions"), the comment gate wants a comment AFTER the move to
  busy, and `implementation_confidence` can ride along on the busy PUT.
- gh on this host: the <ci-account> keyring is dead, the repo remote carries only the username, but
  `printf 'protocol=https\nhost=github.com\n\n' | python C:/buildagents/_agents/gh-credential-helper.py <github-org> get`
  prints a live token (`password=` line) usable as `GH_TOKEN` for `gh`. See
  [[gh-cli-keyring-tokens-as-git-credential-helper-de-embed-1035]].
- Pre-existing red on develop (not mine): 5 backend tests (MoveBoard DoR, 3 WorkflowPolicyEngine
  approval tests, 1 TransitionEvent) and 33 in `AppSidebar.test.tsx`. Compare against a develop
  checkout before chasing them.
- Followups filed instead of promised: board drag-to-zone (task 4768), MCP exposure (task 4769).

## Connections

[[taskmanager-lane-move-writers-inventory-approval-executes-move-4029]] ·
[[taskmanager-4029-sprint-entity-already-on-develop-todo-review-needs-busy-plus-comment]]
