---
title: TaskManager 5440 - four "escape hatch" buttons that pass build and typecheck but fail on every click (nonexistent action key, comment gate, untyped lanes)
source: JengoWork task 5440 review of <github-org>/taskmanager PR #365, 2026-10-14
type: review-pattern
date_integrated: 2026-10-14
tags: [taskmanager, workflow-actions, typed-lanes, comment-gate, backward-transition-map, review, scratch-instance]
relevance_to_jengo: any TaskManager UI that calls api.invokeWorkflowAction - the call site compiles whatever the key and payload are, and the server has four independent ways to refuse it
---

# What the PR did
PR #365 added a row of four buttons (Re-prioritize, Back to draft, Done, Obsolete) to TaskDetailPanel for
tasks in human-input / human-approval lanes. Each button is one `secondaryLaneAction(key)` ->
`POST /api/items/{id}/actions/{key}` with `{override:true}`. 59 lines, no tests, build and tsc clean.
Verdict: CHANGES REQUESTED, task -> todo, review_confidence 15, test_confidence 8.

# What a real run showed (scratch instance, Chromium, board shaped like board 3)
Every click ended in an error banner and the task stayed in its lane (4/4 dead):
1. **`done` is not an action key.** `WorkflowActionCatalog.All` has prioritize, schedule, refine, quote, plan,
   execute, accept, obsolete, approve_obsolete, ask_input (+ per-lane back-steps). `done` -> 404
   "unknown workflow action 'done'". The merged #5429 quick-mark ("..." menu) calls the same dead key.
   The way to done is `accept` (two destinations, needs targetSwimlaneId) - and done only via acceptance.
2. **Backward / explanation-lane moves need the ACTOR's own comment** (422 gate `comment`, "a comment written
   by someone else does not count"). `override:true` does not waive it. A button with no comment field can
   only work if the human happened to post a comment first (verified: own comment via
   POST /api/v2/task/{id}/comment, then the action returns 200).
3. **The backward movement map is a hard gate, override included.** Re-prioritize from `quotation approval`
   -> 403 `backward_transition` (only Refine is a valid back-step there). `hard` failures in InvokeAction are
   checked before `overriding` is consulted.
4. **Action keys are stage commands, not lane names.** "Back to draft" sent `refine`, which resolves to
   `refined` (the refinement backlog the refine agent polls), not to the draft lane.
5. **Visibility keyed on `lane.laneType` only.** Lanes on the default template and on live board 3 are
   untyped (laneType null, executionMode `waiting`); the row never rendered there (checked on an untyped
   board). Typing is a human-run post-deploy script (scripts/configure_board3_lane_types.py, dry-run by
   default). The server derives the meaning of untyped lanes (HumanViewController.ColumnOf,
   VerifyGateService.IsHumanInputLane); a UI predicate that only knows the typed vocabulary silently differs.

# How to review this class fast
- Do NOT stop at tsc/vitest: the action key and the payload are plain strings, so nothing in the toolchain
  can know they are wrong. Probe every (lane x action) pair with the exact payload the button sends, as an
  admin, against a scratch instance seeded like the live board (type the lanes the way the post-deploy
  script does). Do it twice: without and with a comment - the diff between the two runs names the gate.
- Seed tasks WITH scores (value/effort/urgency/intent/impl/review confidence) or creation in a gated lane
  422s before you test anything.
- Read the live lane list first (GET /api/boards/{id}/swimlanes): it tells you in one call whether a typed-lane
  predicate can ever be true on the board the feature is for.
- Spec lines that the diff silently drops are cheap to grep for: "confirmation", "propose", "compact row" ->
  no dialog call, no `targetSwimlaneId`, no CSS rule for the new class name.

# Side finding
`TaskDetailPanel.test.tsx > the pinned header holds the title and the phase/lane badge and nothing else`
fails on develop 758d56d as well (expected textarea, got div) - red since #5429 merged. Compare against
the base commit before attributing a failing test to a PR (node_modules junction into the review worktree
makes this a one-minute check).

# Environment notes
Scratch instance: `ASPNETCORE_ENVIRONMENT=Development`, `ConnectionStrings__Default=Data Source=<file>`,
`dotnet run --no-build --no-launch-profile --urls http://<ip-address>:<port>`, frontend built with
`npx vite build` into TaskManager.Api/wwwroot; `GET /api/auth/login` signs in the dev user (admin). Start it
with PowerShell Start-Process and keep the PID; killing the PID freed the port.
