---
title: TaskManager 5993 - "draft lane missing from Needs Human Attention" is not a bug: Draft is excluded by design, so it is a new fifth column; overlaps 5991; triaged V8/E5/U8/IC70
source: JengoWork task 5993 (board 3, TaskManager), session agent-68b3ef, 2026-10-20
type: discovery
date_integrated: 2026-10-20
tags: [taskmanager, jengowork, human-attention, human-view, draft-lane, prioritize-phase, score-pass, status-names]
relevance_to_jengo: whoever refines or builds 5993 / 5991 needs the real touch points; whoever scores a Prioritize-phase task needs the status-name trap below
---

# The ask
Live meeting A8NAKO, 2026-10-20: the owner wants "draft" as the FIRST column of the Needs Human Attention screen ("still not there"). 5993 is the isolated slice of the 6-column redesign task (5991, no PR yet).

# What the code says (origin/develop 73fd6199)
- `HumanViewController.ChipOfStage` returns null for Draft ("Draft / Archive / custom lanes: not part of this view"), so `ColumnOf` returns null for any draft task. The column is absent on purpose, not by regression.
- The board-views epic picture (5408) had exactly 4 columns (input / approval / acceptance / release) with no Draft; the owner's new spec overrides that, so the work is a NEW fifth column.
- Touch points: `enum Column` + `ColumnOf` + `ColumnsDto` (needs a Draft list, additive) + home scope + `ColumnFilterKeys` + totals/chips in `HumanViewController.cs`; `COLUMNS`, `collapsed`/`shown` state, i18n en+nl, CSS grid in `frontend/src/HumanAttentionView.tsx` / `.css`; tests in `HumanViewApiTests.cs` and `HumanAttentionView.test.tsx`.
- Trap: `ColumnOf` is also the base of `WaitingKindOf` -> `PersonWorkQuery` / `MyAttention` / profile page. Adding a Draft column there without opting those out would make draft tasks show up as "needs input" in My attention.
- Live board 3 holds 0 tasks in `draft` today (515 non-closed listed), so the column would render empty until someone parks a draft.
- Only open PR touching the view: #529 (Jengo strip prioritize list), different area.

# Score and defaults chosen
V8 / E5 / U8 / IC70. Defaults left for refinement: draft cards offer Open only; no stage chip, not counted in the header total. 5991 adds the same column, so schedule them together or do 5993 first.

# Status-name trap (second sighting today, see 5990 and 5987)
Board 3 has no lane called `prioritized`. `PUT status=prioritized` -> HTTP 400 "does not exist on this list". The hand-off lane is `prioritize ready` (`prioritize input` for a blocked question); the PUT to `prioritize ready` returned 200 and the task cascaded on to `schedule backlog` with no hold at IC70. Read the lane names with `GET /api/v2/list/3` before the status PUT. The Prioritize lane text still says "prioritized", so a comment that says "moving to prioritized" is harmless but loose.
