---
title: TaskManager Story Points field + actor-independent refinement-exit gate, plus a confirmed ambient-repo-staleness trap
source: JengoWork task 851 (board 3, "Add story points field + fill in during refinement")
type: discovery
date_integrated: 2026-09-01
tags: [taskmanager, jengowork, clickup-compat, verify-gate, refinement, story-points, worktree-staleness]
relevance_to_jengo: Confirms the "3 wiring points" pattern generalizes to a 4th field, ships a new actor-independent Definition-of-Ready gate class, and catches a concrete case of the ambient-base-repo-staleness trap already warned about generically elsewhere.
---

# Story Points field + refinement-exit gate (task 851)

## Core Claims

1. Added `WorkItem.StoryPoints` (nullable int) to taskmanager following the exact "3 wiring
   points" pattern documented in `jengowork-clickup-v2-value-effort-not-exposed-task468.md`
   and its task-470 addendum: (1) entity + self-heal `ALTER TABLE`, (2) native
   `WorkItemsController`/`TasksController`, (3) `ClickUpV2Controller` (`story_points` on
   `TaskShape` for GET/list, and the `V2UpdateTask` record for PUT). Fixed the v2-exposure
   gap from the start this time instead of shipping it broken and needing a follow-up task,
   by grepping the value/effort history first. PR <github-org>/taskmanager#30.
2. **New gate class: `VerifyGateService.CheckLeavingRefinement`, applied to every actor
   (human or agent), unlike the existing `CheckTargetLane` (agent-only permission gate).**
   Blocks any move out of a `refinement`-kind lane while `StoryPoints` is null. This is a
   *data-completeness* rule (a Definition-of-Ready precondition), not an access-control rule
   — the distinction matters because `docs/verify-gate-design.md`'s existing gate table is
   entirely actor-scoped (`mover is not an agent`), and a completeness gate needs a
   different signature (`(fromLane, toLane, currentValue)`, no `actorIsAgent` parameter at
   all) and a different justification comment, or a future reader will assume every gate in
   the file follows the actor-permission shape. Wired into every endpoint that can move a
   WorkItem out of a lane: native `Move`/`MoveToBoard`, `TasksController.Transition`, and
   `ClickUpV2Controller.UpdateTask`'s status-change branch — the last one computes the
   "would-be" new StoryPoints value from the SAME request body being PUT (not the
   pre-update persisted value), so an agent can supply `story_points` and `status` in one
   call and unblock its own move atomically, rather than needing two round-trips.
3. **CONFIRMED LIVE (2026-09-01): task 468's Value/Effort v2-PUT fix (PR #6) has deployed to
   `tasks.a client project.com` production.** Multiple prior knowledge docs
   (`jengowork-clickup-v2-value-effort-not-exposed-task468.md`, and the
   `clickup-refinement.md` skill's own caveat as of task 784, 2026-08-26) documented this as
   "deployed server silently ignores value/effort on v2 PUT, treat as best-effort." A direct
   live check this session (`curl -X PUT .../api/v2/task/851 -d '{"value":4}'` followed by a
   `GET`) showed it round-trips correctly now — the caveat was stale. Updated
   `clickup-refinement.md` to reflect this and to add the parallel Story Points guidance
   (which itself starts in the SAME "may not be deployed yet, verify via a live GET before
   trusting it" state PR #30 hasn't shipped to production as of this writing).
4. **Confirmed instance of the generic "ambient base-repo checkout can be stale" trap,
   specific to taskmanager.** Before allocating a worktree, an Explore-agent research pass
   read `ClickUpV2Controller.cs` from the ambient `C:/projects/taskmanager` checkout (no
   `-<taskId>` suffix) and reported "does not expose Value/Effort/Score at all today" — this
   was accurate for THAT stale checkout but wrong for `origin/develop`, which already had
   task 468's fix merged. The mismatch was caught only because a subsequent `Edit` call
   against the freshly-created worktree (correctly checked out from `origin/develop`) failed
   with "string to replace not found" — the safety net was an accidental side effect of the
   Edit tool's exact-match requirement, not a deliberate check. **Actionable fix for next
   time:** after allocating the worktree, re-read (or `git diff` against the ambient
   checkout) any file a pre-worktree research pass already summarized, before trusting that
   summary to write the first line of code — don't rely on an Edit-tool string-mismatch to
   catch it by luck.

## Architecture / Mechanism

Gate signature contrast (why a completeness gate can't reuse `CheckTargetLane`'s shape):

```csharp
// Existing — actor-permission gate, scoped by actorIsAgent:
public static string? CheckTargetLane(Swimlane toLane, bool actorIsAgent) => ...

// New — data-completeness gate, scoped by domain state, no actor parameter at all:
public static string? CheckLeavingRefinement(Swimlane fromLane, Swimlane toLane, int? storyPoints)
{
    if (fromLane.Id == toLane.Id) return null;
    if (!string.Equals(fromLane.LaneKind, LaneKinds.Refinement, StringComparison.OrdinalIgnoreCase)) return null;
    if (string.Equals(toLane.LaneKind, LaneKinds.Refinement, StringComparison.OrdinalIgnoreCase)) return null;
    return storyPoints == null ? "story points must be set before a task can leave refinement" : null;
}
```

Callers combine both gate families with `??` short-circuit, e.g.:
```csharp
var violation = VerifyGateService.CheckTargetLane(lane, isAgent)
    ?? VerifyGateService.CheckLeavingRefinement(fromLane, lane, item.StoryPoints);
```

`docs/verify-gate-design.md`'s aspirational "leaving refinement" row (a `VerificationCheck`/
`VerifyExempt`/`ReviewApproval` design, none of whose types exist yet) was left unbuilt —
this ships a simpler, independent mechanism first, with an explicit note in the doc pointing
future readers at what's actually real vs. still just a design sketch.

## Implications for Jengo

- The "3 wiring points, always" rule for a new `WorkItem` field (task 468/470's finding) now
  has a 3rd independent confirmation — safe to treat as load-bearing for any future
  taskmanager field-addition task, not just a two-data-point coincidence.
- When a JengoWork field-exposure gap is *suspected* stale (a skill doc or knowledge doc says
  "not yet deployed, treat as best-effort"), a single live curl round-trip against production
  is cheap and can retire a caveat that's been silently wrong for days — don't assume a
  documented gap is still open without a fresh check, symmetric to the existing
  "don't assume a documented blocker is still true today" guidance for `blocked` tasks.
- A gate with no actor parameter is a legitimate, distinct gate shape from every existing
  example in `verify-gate-design.md` — worth remembering as a template the next time a task
  asks for "field X must be filled in before Y" rather than "only humans/agents may do Z".

## Connections to Existing Knowledge

- [[jengowork-clickup-v2-value-effort-not-exposed-task468]] — the origin of the 3-wiring-points
  rule and the NextStep-field confirmation this task is the 3rd data point for.
- Generalizes the "ambient base repo checkout can be stale" warning already present in
  `jengo-system-private/CLAUDE.md`'s a client-platform verification notes to a concrete,
  independently-discovered taskmanager instance.
