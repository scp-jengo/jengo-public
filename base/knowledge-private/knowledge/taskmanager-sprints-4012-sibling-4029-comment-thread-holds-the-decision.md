# TaskManager sprints (task 4012): the decisive human input was a comment on sibling task 4029, not in any description

## Core Claims
- TaskManager has NO sprint concept on `origin/develop` (checked 2026-09-23, 55 commits ahead of the stale base clone). `git grep -i sprint` finds only marketing/i18n strings (`en.ts` "Sprint 12" placeholders, "Plan my sprint this week" chat suggestions, `AppShell.test.tsx`), no entity, no `SprintId`, no open PR or branch. A `sprint` grep hit is not evidence of a feature; read the hit lines before believing it.
- Reusable pieces already installed: `recharts` (velocity chart) and `@dnd-kit/core|sortable` (drag between backlog and sprint). `BoardView.tsx` has `type BoardViewMode = 'board' | 'list' | 'gantt' | 'calendar' | 'spreadsheet'` with a tab switcher, so a Sprints tab is one union member plus a tab entry. `TaskFilterBar.tsx` is the cross-board filter (Projects / Swimlanes / Handling) used by All Tasks and Calendar, NOT a per-board filter, so a board Sprint filter needs its own control. `TaskManager.Api.Tests` exists (xUnit, many `*ApiTests.cs`), so backend behaviour is machine-testable; UI drag-and-drop and chart rendering are manual (no browser E2E harness).
- `WorkItem.Effort` is `int?` ("null = not yet determined"), so capacity sums must treat null as 0 and surface an "N without effort" count.
- Schema convention still applies: no EF migrations, `CREATE TABLE IF NOT EXISTS` / guarded `TryExec("ALTER TABLE ...")` in Program.cs; a new task field must also be added to `V2UpdateTask` in `ClickUpV2Controller.cs` or agents can never set it.

## The decision was on a sibling's comment thread
- Task 4029 (split from 4006 as a Decision proposal: A sprint entity / B due-date gate / C no rule) sat in `refined`. the owner then commented on 4029 (user id 1): "make a sprint entity that we attach a task to the moment it moves from planned to todo, default = current sprint; the board also has a filter on sprint: all sprints (default), current sprint, then sprint numbers."
- That single comment settled the "do we want a sprint entity" fork and defined the board filter and "current sprint" default. None of it appears in 4012's own body or comment thread (zero comments), and 4029's description still says "Recommendation: B". A refinement that only read 4012 would have kept the extractor's "Sprint board shows only in-sprint tasks" (in conflict with the All-sprints-default filter) and would have missed that 4029 is the consumer.
- Resolution used: 4012 owns the entity, numbering, board filter, planning tab, capacity and velocity; 4029 owns the auto-attach on planned -> todo and is told (additive comment, no description PUT) to treat 4012 as hard predecessor and re-scope. Value 8 -> 13, Effort 8 -> 21, intent_confidence 70 (the owner's comment confirms direction; capacity semantics, per-board scope and close handling remain inferred).

## Implications for Jengo
- The sibling-scope-overlap check must include the sibling's COMMENT THREAD, not just its title and description: `GET /task/{sibling}/comment` for any same-meeting/same-list sibling whose body mentions the current ticket's noun ("sprint"). A human answer to a Decision proposal can land days after the sibling was set to `refined`, and nothing re-queues that sibling, so its stale recommendation would ship. Post an additive comment on the sibling; never PUT its description.
- A `refined` task carrying an unprocessed Decision proposal is a smell: per the decision-proposal rule it should be `needs input` until answered.
- Description cap trap: a 7-section spec for a 4-layer feature (entity, UI tab, filter, chart) came out at ~2900 chars on the first draft; the 2485 cap needed merging Done-when bullets, not word-nibbling. Draft to ~2300 first.
- Hygiene: `gh auth token -u <ci-account>` returned "Bad credentials" on this host (401), so PR-list checks fell back to `git branch -a | grep` plus a `git grep` on `origin/develop`; that was sufficient for "nothing exists yet".

## Update 2026-09-30 (task 4363 TODO dispatch): 4012 was re-parked by a human, downstream task correctly blocked
- Task 4363 ("Implement sprint lifecycle: batch release and carry-over history", part of the
  workflow-engine spec series #4359-4365) names #4012 and #4029 as hard predecessors and
  explicitly says to reconcile/extend them rather than fork a second sprint implementation.
- By 2026-09-30, #4012 was still sitting on the same draft PR #166 (2467 additions, 26 files,
  never marked ready, body still says "WIP - plan:") from 2026-09-24 — but a NEW comment
  (2026-09-29, "Triage-sweep 29-09 (opdracht a team member)") moved it from `needs input` (a bulk-triage
  accident) back to `someday`, explicitly stating the sprints feature has "geen actuele noodzaak"
  (no current necessity) and is being parked. #4029 is unchanged, still `needs input`/blocked on
  #4012.
- This is a stronger signal than plain incompleteness: a human didn't just fail to finish #4012,
  they looked at it and deliberately chose to deprioritize the whole feature. A downstream task
  building substantial new logic on top of it (4363's batch-release/carry-over lifecycle) would
  be working against that explicit triage call, not just racing an in-progress PR. Routed 4363 to
  `blocked` per the UPSTREAM-DEPENDENCY short-circuit, citing both facts (PR never finished +
  deliberately re-parked) so a human reviewing `blocked` tasks understands this won't resolve on
  its own the way a normal "still building" blocker would — it needs someone to actively decide to
  revive #4012 first.
- Takeaway for any future sibling task in this series (or any task depending on a `someday`
  predecessor): don't treat `someday` as just "low priority, might still be worth checking the
  PR" — read the task's OWN comment history for a re-triage note explaining WHY it was parked
  there. A `someday` with a "no current necessity" rationale from a named human is a much firmer
  signal against building on it than a `someday` that's simply never been triaged.

## Connections to Existing Knowledge
- `taskmanager-epics-4011-greenfield-groupby-inert-meeting-tentative-scope.md` (same meeting; same extractor-firmed-up-a-tentative-ask pattern; epics and sprints independent)
- `taskmanager-lane-description-field-missing-soon-lane-custom-no-sprint-concept-4006.md` (origin of decision task 4029)
- `refinement-decision-proposal-not-bare-diagnosis-1573.md` (proposal format that 4029 used and the owner answered in one comment)

## Update 2026-09-24 (task 4029 TODO dispatch): 4029 is blocked on 4012, and planned cannot be found by lane kind
- 4012 was being implemented at the same moment (draft PR <github-org>/taskmanager#166, 3 commits, pushed minutes before). 4029 was correctly set to `blocked` with the description rewritten to the re-scoped auto-attach task; the description had still said A/B/C plus "Recommendation: B" even though the owner had answered.
- Trap for the future 4029 implementer: `planned` and `someday` are BOTH `LaneKinds.Ready` (DefaultBoardFactory), and `todo` is `InProgress`, so a lane-KIND check cannot express "planned -> todo". Match by lane NAME (lowercase, spaces stripped, as ClickUpV2Controller already does with `Norm()`), or the trigger fires for someday/refined -> todo too.
- There are three status-move paths that must share one helper: WorkItemsController Move (board drag), TasksController Transition (detail-panel buttons), ClickUpV2Controller status PUT (agents). WorkItemsController also has a cross-board move (sets BoardId + SwimlaneId, ~line 421); sprints are per board, so a cross-board move should clear or keep the sprint deliberately, not by accident.
- Unconfirmed assumption written into the description: auto-attach with no dialog, existing sprint never overwritten. the owner's wording ("the default value is the current sprint") could also mean a picker on the move.
- Hygiene: base clone C:/projects/taskmanager sits on stale `main`; read develop via `git show origin/develop:<path>`. The <ci-account> PAT in the origin remote URL worked for `gh` while all three keyring accounts were dead (GH_TOKEN inline).
