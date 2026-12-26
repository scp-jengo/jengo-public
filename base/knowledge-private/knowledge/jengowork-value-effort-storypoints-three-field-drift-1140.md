---
title: JengoWork's Value/Effort/Story Points are three unreconciled fields, and the refinement skill doc's own worked example implied Story Points is a "refined"-only step
source: JengoWork task 1140 (refinement session), 2026-09-01
type: pattern
date_integrated: 2026-09-01
tags: [jengowork, taskmanager, refinement, story-points, scoring, skill-doc-gap]
relevance_to_jengo: names a concrete schema/UX gap in Jengo's own task-tracking system, and fixes a documentation gap in the refinement skill every backlog-refinement session runs
---

# JengoWork Value/Effort/Story Points drift

## Core Claims

1. JengoWork (`taskmanager` repo, `TaskManager.Api/Entities.cs`) tracks three independent estimate fields on a `WorkItem`: `Value` (int, 1-5, default 3), `Effort` (int, 1-5, default 3), `StoryPoints` (int?, nullable, clamped 0-100, no default, no Fibonacci enforcement). Despite the refinement skill doc treating Value/Effort and Story Points as "roughly the same signal," the schema stores them as three genuinely separate numbers that can silently disagree.
2. A server-side gate (`VerifyGateService.CheckLeavingRefinement`, PR <github-org>/taskmanager#30, merged 2026-09-01) blocks moving a task OUT of a refinement-kind lane while `StoryPoints` is null, returning a 403. It only fires when the destination lane is NOT itself refinement-kind — moving `backlog` → `refined` or `backlog` → `needs input` does not trigger it, since both endpoints are refinement-kind lanes.
3. The 403 this gate produces is invisible in the Batch Review UI (`BatchReview.tsx` `transition()` has no try/catch around the API call — an unhandled promise rejection) and, on the Board, renders as a plain inline red-text `<div className="error">` pinned above the lanes (`BoardView.tsx:229`), not a modal — despite the app already having a `.modal-backdrop`/`.modal` CSS pattern hand-duplicated across four other components (`ApiKeysModal.tsx`, `LaneSettings.tsx`, `BoardAccess.tsx`, `RoleSettings.tsx`).
4. The refinement skill doc's (`jengo-system-private/skills/clickup-refinement.md`) only worked Phase-4 PUT example for Story Points bundles it with `status:"refined"` — there was no explicit instruction or example for the `needs input` branch, even though the gate itself never forces the issue there (see claim 2), making it easy for a refining agent to leave all three fields at their defaults on any task that stalls at `needs input`.

## Key Concepts

- **Refinement-kind lane:** a `LaneKind` bucket (`VerifyGateService`/`LaneKinds.Refinement`) that appears to include `backlog`, `needs input`, and `refined` together — the gate only cares about crossing OUT of this bucket (e.g. into `todo`), not about movement within it.
- **Silent-until-later-dispatch gap:** because the gate doesn't fire on `backlog`→`needs input`, an agent that skips scoring on that path pays no immediate penalty — the cost lands on a LATER agent/human who reopens the same task with less fresh context and has to redo the estimation from scratch, or hits the 403 for the first time when finally trying to move it to `todo`.

## Architecture / Mechanism

the owner's own stated design intent (task 1140) is that this should collapse to exactly two fields — Value ("Value Points") and Effort (subsuming the current separate Story Points concept) — both scored on one open Fibonacci-style scale (1, 2, 3, 5, 8, 13, 21...) instead of today's mismatched 1-5 / 1-100 ranges. That redesign is real implementation work (schema + gate + two frontend surfaces + skill doc), scoped as JengoWork task 1140 (moved to `refined`, value=3, effort=4, story_points=4) — not something a refinement pass should build.

## Implications for Jengo

Two separate but related problems, only one of which is safe to self-fix during a refinement session:
- **Safe to fix immediately, no code/schema change:** the skill doc's own gap (claim 4) — refinement should keep populating Value/Effort/Story Points on a `needs input` outcome, not just on `refined`. Fixed same-session: `jengo-system-private/skills/clickup-refinement.md` now has an explicit `needs input`-branch instruction and worked PUT example, right after the existing Story Points section.
- **Not safe to self-fix during refinement — real implementation work, belongs to task 1140:** collapsing three fields to two, moving the gate to key off Effort instead of a separate StoryPoints column, and replacing the Board's top-banner + Batch Review's silent failure with a shared popup component.

## Connections to Existing Knowledge

- Builds directly on the two prior Value/Effort/Story-Points additions to the same skill doc (task 468, 2026-08-18; task 851 / PR #30, 2026-09-01) — this is the third refinement in the same lineage, closing the gap the second one left.
- Same family as other "skill doc's worked example implies a narrower scope than the underlying rule actually has" gaps this system has hit before (e.g. the description-PUT recheck gap, `refinement-description-put-recheck-gap-before-status-recheck.md`) — a worked example is read as the full spec unless it explicitly names the branch it's NOT covering.

## Actionable Takeaways

- When adding a worked example to a skill doc for a rule that has more than one valid outcome branch (e.g. `refined` vs `needs input`), show (or explicitly call out the absence of) an example for every branch — not just the common-case one — or a future reader will treat the shown branch as the whole rule.
- A field-drift smell (three fields serving "the same signal" on different scales, with defaults that make them look populated even when nobody made a real estimate) is worth flagging as its own ticket the moment it's noticed, even mid-task — it's cheap to name and expensive to leave silently accumulating cross-field disagreement.
