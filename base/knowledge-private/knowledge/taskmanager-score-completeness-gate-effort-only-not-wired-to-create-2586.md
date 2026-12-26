---
title: TaskManager's score-completeness gate only checks Effort (not Value/IntentConfidence) and is never wired into task creation
source: JengoWork task 2586 (refinement session, board 3/TaskManager)
type: pattern
date_integrated: 2026-09-07
tags: [taskmanager, jengowork, verify-gate, refinement, score-gate, dedupe, field-mutator-sweep]
relevance_to_jengo: explains the exact root cause of the 2026-09-06 incident (35 [experiment-gate] tasks + 1 SEO task landing in todo with all scores null) and extends an already-documented gate-coverage pattern to a second, later-added gate function.
---

# TaskManager score-completeness gate: Effort-only, create-path blind spot

## Core Claims

1. `VerifyGateService.CheckLeavingRefinement` (added task 851, PR #30) is the ONLY
   data-completeness check in the codebase today, and it checks **only `Effort`**. Despite
   the refinement skill's own "VALUE, EFFORT & INTENT CONFIDENCE... mandatory" framing,
   `Value` and `IntentConfidence` have never been added as blocking conditions anywhere —
   grep confirms both fields are read/written throughout the API but never validated.
2. `CheckLeavingRefinement` only fires on a lane-*transition* (it takes `fromLane`/`toLane`).
   Task creation has no `fromLane`, so neither create endpoint
   (`WorkItemsController.Create`, `ClickUpV2Controller.CreateTask`) calls it at all — only
   the unrelated `CheckTargetLane` (agent-only, done/closed permission gate) runs on
   create. Net effect: an agent-key POST can create a task directly in `todo` (or any
   non-done/closed lane) with `value`/`effort`/`intent_confidence` all null and nothing
   blocks it. This is exactly what happened on 2026-09-06 (35 `[experiment-gate]` tasks + 1
   SEO task, JengoWork board "Jengo AGI").
3. This is the SAME structural gap `taskmanager-verify-gate-must-cover-every-swimlaneid-mutator.md`
   (task 2) already named and fixed for `CheckTargetLane` — but it recurred for
   `CheckLeavingRefinement`, added later (task 851), because that gate's very shape (keyed
   on `fromLane`) makes "just call it from create too" not obviously applicable the way a
   `(toLane, actorIsAgent)`-shaped permission check is. A completeness gate needs an
   explicit "there was no prior lane, treat this as if leaving an implicit
   not-yet-refined state" branch to cover create, which nobody added when the gate was
   built.
4. No duplicate-name detection exists anywhere in the repo (confirmed by grep for
   duplicate/similar/trigram/levenshtein/normalize) — it is a net-new feature, not a
   config toggle or dormant code path.

## Key Concepts

- **Score-completeness gate vs. permission gate**: two structurally different gate
  families already coexist in `VerifyGateService` (`CheckTargetLane` — actor-scoped,
  origin-agnostic; `CheckLeavingRefinement` — data-scoped, requires both `fromLane` and
  `toLane`). A field-mutator sweep for gate coverage has to be re-run **per gate
  function**, not once for the file as a whole — fixing the sweep gap for one gate
  (task 2) does not retroactively cover a second gate added later with a different
  signature.
- **Agent-vs-human auth has two distinct checks with different strength**:
  `IamAuthorization.IsAgent(ctx)` is transport-level (true for ANY API-key-authenticated
  caller, including a human's personal key); `IsAgentUser(ctx)` reads the real
  `User.IsAgent` DB flag. Every existing verify-gate check correctly uses the stronger
  `IsAgentUser` — any new gate must do the same, not the weaker transport check.

## Implications for Jengo

- When a NEW data-completeness gate is added to `VerifyGateService` for a `WorkItem`
  field, explicitly ask "does this field also need enforcing at CREATE time, where there
  is no `fromLane`?" as its own design step — do not assume a `(fromLane, toLane)`-shaped
  gate structurally covers create the way an origin-agnostic gate does.
- Any future "why did an agent-created task skip scoring" investigation on this repo
  should check BOTH gate families (target-lane permission AND leaving-refinement
  completeness) against BOTH mutator paths (create AND transition) — a fix that only
  patches one gate/one path leaves the other 3 combinations open.

## Connections to Existing Knowledge

- [[taskmanager-verify-gate-must-cover-every-swimlaneid-mutator]] — the original
  field-mutator-sweep finding (task 2, `CheckTargetLane`); this doc is the second,
  independent confirmation that the same sweep must be repeated per gate function.
- [[taskmanager-story-points-refinement-gate-851]] — introduced `CheckLeavingRefinement`
  itself and documented it as a new "data-completeness, no actor parameter" gate shape;
  did not extend it to Value/IntentConfidence or to the create path.
- [[jengowork-value-effort-storypoints-three-field-drift-1140]] — confirms StoryPoints was
  collapsed into Effort per the owner's task-1140 design intent, which is why
  `CheckLeavingRefinement` keys on `Effort` today rather than a separate StoryPoints
  column; consistent with what this session found in the live code.

## Actionable Takeaways

- Ticket refined as JengoWork task 2586: extend `CheckLeavingRefinement` (agent-actor only,
  to avoid changing existing human behavior) to also require `Value` and
  `IntentConfidence`, and call an equivalent completeness check from both create
  endpoints when the target lane is not intake/refinement-kind. Add duplicate-name
  detection on create as a separate, genuinely new feature.
- Recommended keeping the existing 403 + `TransitionViolation` logging style for the new
  create-path check, for consistency, rather than introducing the 422 the original bug
  report suggested — a technical-notes call, not a needs-input fork.
