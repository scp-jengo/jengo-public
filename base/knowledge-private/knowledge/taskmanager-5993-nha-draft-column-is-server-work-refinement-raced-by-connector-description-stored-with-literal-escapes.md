# TaskManager 5993 - NHA draft column is server work; refinement dispatch raced by the connector (2026-10-20)

Task 5993 (board 3, meeting A8NAKO): "draft" lane missing from the Needs Human Attention (NHA) screen. A refinement-lane handler session was dispatched at 08:31:32 under the TODO template. Within 90 s the ChatGPT connector (API key attributed to the owner) wrote the description, set implementation_confidence 82, moved refinement backlog -> refinement ready, recorded quote v1/v2 (EUR 100) and the task ended in `plan backlog`. Handler run 63 went `superseded` ("moved to 'refinement ready' by the owner without a handler outcome").

## What the session did
- Did NOT rewrite the description: the activity log shows "quote v1 recorded for spec 51dab5c0 / quote v2 confirmed for the current spec", so a description edit would change the text the quote was recorded against (side effect not verified, avoided).
- Posted ONE additive comment (30212): TL;DR, six traps found in develop (73fd6199), the missing "How to review" section, a note on the description. No move, no scores.

## Facts found in code (origin/develop 73fd6199) - reuse for the implementation
- The NHA view is fully server-derived (HumanViewController, GET /api/boards/{id}/human-view and /api/human-view). `ColumnOf` returns null for the Draft stage because `ChipOfStage(Draft)` is null; `ColumnsDto` has Input/Approval/Acceptance only. A draft column is therefore server work (DTO list, `ColumnFilterKeys`, filter handling) plus client work (COLUMNS in HumanAttentionView.tsx, api.ts types, en/nl strings, CSS), not a frontend-only change.
- Board 3 lanes: `draft` = LaneType backlog, kind none, PhaseName Draft (verified via task 6008); `draft ready` = LaneType ready, PhaseName Draft (template + PhaseBackfillTests fixture). Both resolve to the Draft stage, so a stage-only predicate would also pull the auto-hop lane into the column - key on lane type too.
- `HumanViewController.WaitingKindOf` (public, built on `ColumnOf`) feeds My attention (MyAttention.cs) and the person profile (PersonWorkQuery.cs). Adding a Draft value to the shared classification risks counting drafts there; a separate draft predicate in BuildAsync keeps chips (ChipKeys has no draft), the header total and the Jengo strip unchanged.
- Layout trap: `.hv-columns` is `repeat(4, minmax(250px, 1fr))` with the 2-column breakpoint at 1100px. Five columns need ~1300px, so 1100-1300px would overflow. The summary line "{{count}} tasks ... {{columns}} columns" uses COLUMNS.length, so test assertions of "4 columns" in HumanAttentionView.test.tsx change.
- Open PR #529 (Jengo strip prioritize list) edits the same eight files: controller, view, css, api.ts, en, nl, both test files. Merge develop before the PR.
- Ready button and "add a draft in the view" belong to NHA v2 (task 5953, first checklist item) and depend on 5955 (stale `default_transitions` on the old `draft` lane still point at pre-model routes).
- Live test data: board 3 held 12 drafts (tasks 6003-6014) at 08:30.

## Connector description defect
The connector stored the description with LITERAL backslash-n and backslash-quote characters (char codes 92,110), so the UI shows one run-on line. Check `[ord(c) for c in d[10:16]]` before trusting a connector-written description. Related race family: [[jengowork-handler-session-no-correlation-id-cannot-report-outcome-5958]] (handler runs stay `dispatched`/`superseded`; the outcome endpoint is unusable) and task 5991/5992/5953 NHA notes.

## Reuse
For a refinement dispatch where `GET /api/items/{id}/handler-runs` shows the run `superseded` and the task already sits two lanes further: verify the new description against code, add the missing DoR parts as a comment, leave description and scores alone.
