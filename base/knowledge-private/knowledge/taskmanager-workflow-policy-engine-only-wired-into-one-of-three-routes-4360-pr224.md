---
title: "A new server-side gate wired into only the drag-and-drop route leaves the ClickUp-v2 PUT route (real agent traffic) unprotected"
source: JengoWork task 4360 (taskmanager repo), workflow policy engine, PR #224, 2026-09-29
type: pattern
date_integrated: 2026-09-29
tags: [taskmanager, verify-gate, authorization, code-review, workflow-engine, enforcement-completeness]
relevance_to_jengo: "TaskManager/JengoWork has THREE separate HTTP routes that can change a task's lane (drag-drop, Batch Review one-click, ClickUp-v2 status PUT), and Jengo's own agent tooling (jengo-agi, MCP, every curl-based status update in this very prompt template) exclusively uses the third one. A gate that is only wired into the first route tests clean in a browser and is completely bypassable by every real agent call."
---

# A new gate wired into only the drag-and-drop route leaves agent traffic unprotected

## Core Claims

1. TaskManager has three independent controller actions that can move a `WorkItem`
   to a different lane: `WorkItemsController.Move` (drag-and-drop), `TasksController.Transition`
   (the Batch Review one-click button), and `ClickUpV2Controller.UpdateTask` (the
   ClickUp-v2-compatible status PUT). Every existing gate (score-completeness, the
   comment gate, admin override) is wired into all three identically — this is the
   established convention, not incidental duplication.
2. **Confirmed TWICE in the same session (task 4359's `CheckAllowedTransitions` gate,
   then task 4360's `TransitionPolicy`/`CheckTransitionPolicy` gate) that a brand-new
   gate gets wired into `WorkItemsController.Move` only**, and ships with a PR body/test
   plan that reads as complete (its own integration tests all exercise the Move endpoint,
   pass cleanly, and the PR self-describes as done). Nothing about writing or reviewing
   the Move-only version looks incomplete from inside that one route.
3. **This is the single highest-consequence place to miss wiring**, not just one of
   three equally-likely spots: `ClickUpV2Controller.UpdateTask` is the literal route
   every jengo-agi/MCP call in this entire orchestration system uses to change a task's
   status (see every ClickUp API section of the TODO/REVIEW dispatch prompts —
   `curl -X PUT .../api/v2/task/{id}`). A gate meant to restrict AGENT behavior
   specifically (task 4360's own AC: "Agents receive stricter policies; no blanket
   agent authority to Done/Obsolete") that isn't wired into this route provides
   approximately zero real restriction on agents — an agent bypasses it for free just
   by using its normal status-update call instead of a UI drag.
4. The gap is easy to miss in review for the same structural reason as
   `[[gate-the-classifier-not-just-the-consumer-869-taskmanager-task2]]`: the visible,
   demoable, easiest-to-test surface (drag-and-drop in a browser) is not the surface
   that matters most for the gate's actual threat model (agent API traffic). Reviewers
   and implementers both gravitate to writing/checking the UI-visible path first and
   stop once it works.

## Detection Method That Worked

Before implementing anything, grep all three controller files for the existing
established gates' call sites and confirm the new PR's own diff appears in the same
count:
```
grep -n "CheckTargetLane\|CheckScores\|CheckCommentGate\|CheckAllowedTransitions\|CheckTransitionPolicy" \
  WorkItemsController.cs TasksController.cs ClickUpV2Controller.cs
```
If an established gate (`CheckTargetLane`, `CheckScores`, `CheckCommentGate`) appears
3 times (once per controller) but a NEW gate from the current PR/branch appears only
once, that is the gap — not a stylistic inconsistency, a real enforcement hole.

## Implications for Jengo

- When reviewing OR implementing ANY new server-side move/transition gate in
  TaskManager, explicitly check it is wired into all three controllers listed above,
  not just the one exercised by whatever test/demo happens to be easiest to write.
  Do this even when a PR's own test suite is green — a green test suite only proves
  the ROUTE IT TESTED works, and the natural place to write an integration test
  (the one you already have a test-client helper for) is the same route that's
  easiest to wire in the first place.
- When implementing a NEW gate meant to constrain agents specifically, treat
  `ClickUpV2Controller.UpdateTask` as the PRIMARY route to wire and test first, not
  the last one added for completeness — it is what actually matters for the gate's
  real-world effect, drag-and-drop is comparatively unimportant.
- A gap found in a sibling task's PR is best filed as its own follow-up rather than
  silently patched in passing; whoever picks it up should start from this document's
  grep method rather than re-discovering the gap from scratch.

## Connections to Existing Knowledge

- [[gate-the-classifier-not-just-the-consumer-869-taskmanager-task2]] — same root
  cause shape (a gate protects the surface that's easy to see/test, not the surface
  that actually matters), different specific mechanism (classifier-vs-consumer there,
  route-completeness here).
- `taskmanager-workflow-foundation-4359-pr221.md` and
  `taskmanager-card-link-newtab-4451-pr222.md` — same task series/session; this
  document is the third TaskManager knowledge doc from the same multi-task workflow-
  engine spec series (#4359-#4365) worked in this session.

## Actionable Takeaways

- Add "grep the new gate's call sites across all three lane-mutation controllers,
  compare the count to an established gate's count" as a standard step before
  marking any new TaskManager transition-gate PR ready for review.
- The next task in this series (#4361 event engine, #4362 DoR/release gates, #4364
  execution guardrails) should budget review time specifically for this pattern,
  since the series is actively producing new gates at a fast pace and the same
  mistake has now occurred twice in two consecutive tasks.
