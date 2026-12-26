---
name: taskmanager-automated-vs-lanekind-two-ai-lane-concepts-668
description: TaskManager (<github-org>/taskmanager) has two separate, only-partially-wired concepts for "this lane is AI-monitored" - Swimlane.automated (frontend-exposed, user-toggleable, but unread by BoardView) and LaneKind (backend-only enum, semantically closer, never exposed to the frontend)
metadata:
  type: project
---

## What

Refining JengoWork task 668 ("color-code the swimlanes jengo-agi monitors - refined/todo/review - differently in the task-count display") surfaced that `<github-org>/taskmanager` (`C:\projects\taskmanager`) already has TWO separate, non-overlapping mechanisms that each partially answer "is this lane AI-relevant," and neither is wired into the actual lane-count UI:

- **`Swimlane.automated`** (bool) - `TaskManager.Api/Models/Entities.cs:81`, exposed to the frontend `Swimlane` type in `frontend/src/api.ts`, user-toggleable per lane via the "Handled by automation (unchecked = handled by a human)" checkbox in `LaneSettings.tsx`. Currently only rendered as a small badge inside the Lane Settings modal itself (`App.css` `.badge.automated`, purple). `BoardView.tsx`'s `Lane` component (the thing that actually renders the per-lane task-count badge, ~lines 206-269) never reads this field.
- **`LaneKind`** (string enum: none/intake/refinement/ready/inprogress/review/testing/done/closed) - `TaskManager.Api/Models/LaneKinds.cs`, backend-only. `LaneKinds.HumanOnly = {Testing, Done, Closed}` gates what agents can PUT via the status endpoint. This maps much more precisely onto "refined/todo/review are AI-active lanes" (via `refinement`/`inprogress`/`review` kinds) than the blunt `automated` bool does - but it has zero presence in the frontend `Swimlane` TS interface at all, not even a grep hit.

Separately, jengo-agi's own orchestrator (`<jengo-root>-agi`) has an unrelated per-ClickUp-board `MonitoredStatuses` config in `project-configuration.json` that explicitly treats `refined`/`testing` as human-owned and strips them - the **opposite** framing from this ticket's premise, on the ClickUp-board side. TaskManager itself has no entry in that file at all, so there is no live jengo-agi config that could be read to derive "which lanes are AI-monitored" for TaskManager's own boards.

## Why it matters

Lane names are explicitly free-form per board (`docs/verify-gate-design.md`), so any future ticket asking to visually/behaviorally distinguish "AI lanes" cannot hardcode literal strings like "refined"/"todo"/"review" - it must derive the distinction from `automated` or `LaneKind`. Task 668 was refined to reuse the already-frontend-wired `automated` field (minimal fix, matches user intent, no backend/API changes needed) rather than wiring up `LaneKind` to the frontend (larger change, more semantically precise, not yet justified by a concrete need).

## How to apply

Before speccing or implementing any future TaskManager ticket that references "AI-monitored," "automation-handled," or "agent-workable" lanes:
1. Check `swimlane.automated` first - it is already frontend-exposed and user-controllable per lane; reuse it unless the ticket specifically needs backend-enforced semantics (e.g. gating something in the API, not just UI display), in which case `LaneKind` is the more correct source of truth and would need a new frontend-exposure PR first.
2. Never hardcode lane names in either frontend or backend code for this purpose - lane naming is free-form per board.
3. If a ticket seems to want jengo-agi's own per-board polling config reflected in TaskManager's UI, note that no such config exists for TaskManager boards today in jengo-agi's `project-configuration.json` - that would be new plumbing, not a read of existing data.

See also [[taskmanager-first-backend-integration-test-project]] and `jengowork-testing-status-server-blocked-review-is-ceiling.md` for other TaskManager status/lane-kind gating precedent.
