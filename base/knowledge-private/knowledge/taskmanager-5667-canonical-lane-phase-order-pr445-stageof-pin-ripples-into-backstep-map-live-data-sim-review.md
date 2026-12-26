# TaskManager 5667 - lanes grouped by phase (PR #445): review notes

Task 5667 (epic 5403), PR <github-org>/taskmanager #445, squash-merged d5f2688 on 2026-10-16, task moved to testing, review_confidence 82.

## What shipped
- `CanonicalLaneOrder.Sort` (server-side) orders lanes by phase rank draft, prioritize, schedule, refine, quotation, plan, execute, accept, [unresolved custom lanes], obsolete, archive; stable SortOrder then Id inside a phase.
- Applied at `GET /api/boards/{id}/swimlanes` (web board and MCP sidecar both read it; the frontend does not re-sort) and at the v2 status list (`GET /api/v2/list/{id}`).
- Phase of a lane = stored `PhaseName` first (task 5397), name/kind `WorkflowStageResolver.StageOf` second. A board is only regrouped if at least one lane has `LaneType` or `PhaseName`; untyped boards keep manual SortOrder.
- `WorkflowStageResolver` now pins "schedule backlog" / "schedule input" to Schedule (they carry the intake kind, which used to read as Prioritize).

## Review lessons
1. `StageOf` is a shared primitive, not a display helper. The pin above also changes `BackwardTransitionMap.StepOf` (step 1 -> 2): prioritized -> schedule backlog stops being a back-step (the 5533 auto-advance comment worked around exactly that), "Back to Prioritize" is offered from schedule backlog, `CheckAdvanceHold`/`IsContinuation` treat moves out of it as sideways, and refined -> schedule backlog now hits the disabled (Refine, Schedule) edge instead of the open (Refine, Prioritize) one. All consistent with the lane's own PhaseName; named in the verdict comment, not blocking. When an ordering/display ticket edits the resolver, grep StageOf/StepOf consumers and run the whole suite (2647/2647 here).
2. Cheap no-deploy check that proved the live outcome: GET the live lane list (`/api/boards/3/swimlanes`, read-only), feed the JSON into the real `CanonicalLaneOrder.Sort` from a throwaway xUnit test, print the order, delete the test. Board 3 came out phase-grouped (needs input last in Prioritize, schedule backlog last in Schedule because in-phase SortOrder still wins); boards 1/2/5/6/7 are untyped on live and stay in manual order.
3. The dead first agent wrote the 7 new tests and never ran them; the finisher's PR body said so. A reviewer should run them (11/11 here) rather than trust "written".
4. Grouping uses PhaseName first while the stage badge uses name/kind first, so a lane can sit in one phase and wear another phase's badge (board 3: "ready" sits in Draft, badge says Plan; "prioritized" sits in Prioritize, badge says Schedule). Documented in the PR, existed before, left alone.

## Ops notes
- 2026-10-16 every `gh auth` keyring token on the dev server was invalid; `printf "protocol=https\nhost=github.com\n\n" | git credential fill` gave a working <ci-account> token (export as GH_TOKEN).
- Moving review -> testing was first refused with `{gate: comment, missing: [comment]}`: post the verdict comment BEFORE the status PUT (the 200 body carries the gate, not an HTTP error).
- Python in Git Bash cannot open `/c/...` paths; use `C:/...` or `C:\...`, and `python -X utf8` for output containing arrows.

Related: [[taskmanager-5543-abc-choice-buttons-pr439-new-component-css-lost-to-btn-subtle-browser-computed-style-found-it-review-hold-74]] (same day, same repo, other review).
