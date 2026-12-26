# TaskManager 5263 - epic auto-cascade: merged PR built the opposite of the AC on purpose (review, 2026-10-13)

## What happened
Task 5263 ("Epic state tracking: auto-cascade status from sub-tasks") says: >=1 sub-task in progress -> epic
**automatically moves** to in progress; all sub-tasks in acceptance -> epic **automatically moves** to acceptance.
PR #309 (<github-org>/taskmanager, merged 2026-10-12, bundle 5260/5263/5264/5266, no reviewer) shipped a
"deliberate no-auto-move reading": progress computed on read plus ONE deduped comment + routing notice when the
last child enters a *terminal* lane. the owner moved the task to `review` on 2026-10-13 saying "merged + deployed but
the PR had no reviewer". Verdict: not approved, `feedback`, review_confidence 40, options A/B/C put to the owner.

## Reusable lessons
1. **A test named for the deviation, whose fixture is the spec's exact trigger state, proves the inversion is
   encoded, not accidental.** `EpicApiTests.AutoCascade_onLastTerminalChild_..._butNeverMovesTheParent` seeds both
   children in `acceptance` (the spec's rule 2 trigger) and asserts the epic stays put. When a PR body says
   "deliberate reading / flagged for X", read that test first - green tests here mean "matches the PR's choice",
   not "matches the task text".
2. **A weaker substitute can miss even its own trigger.** The informational notice fires on *terminal*
   (done/obsolete/archive); the spec's trigger is *acceptance*, which is not terminal (`ChildPositionOf` gives it a
   normal stage position). Compare the substitute's trigger with the spec's trigger, not just "does something fire".
3. **Spec vs sibling gate.** Literal 5263 (auto-move to in progress while siblings are still refining) contradicts
   the 5260 cascade gate (parent cannot leave refining until every child has left refining). The implementer was
   right that it needs a precedence rule - so it is a design call. Do not patch it in review; write the options.
   Options offered: A notice-only (fire at "all in acceptance"); B auto-move on Epics-typed boards only, by the
   system, exempt from the cascade gate for that derived move, plus an `acceptance` lane in the Epics template
   (the template has none: draft, epic backlog, refining, in progress, done, archive); C every board.
4. **Routing:** a post-merge review that finds a flagged-but-unanswered design deviation goes to `feedback` with
   the options (review -> needs input is not an allowed move on board 3, see 5276/4454). Leaving `review` for
   `feedback` needs the agent's OWN comment first (PUT returns 422 gate=comment) - see
   [[jengowork-epic-todo-dispatch-drive-children-unblock-comment-before-move-gate-3629]].

## Verified facts (for the next session on this task)
- Develop tip 8f4f020 contains the merge e720f4f; `EpicApiTests` + `BoardTypeApiTests` 17/17 after
  `dotnet build --no-incremental`; frontend `npx tsc -p tsconfig.app.json --noEmit` 0 errors; vitest
  TaskDetailPanel 64/65 (Auto-fill header test, unrelated, baseline not checked).
- Live v446: `GET /api/v2/task/{id}` carries `parent_id`/`children`/`epic_progress`; "Epics Board (GKPQ0H)" template
  seeded; all 79 boards `boardType=code` (no epics board exists, so nothing is separated yet).
- Self-heal ordering OK (ParentId/BoardType ALTERs next to MeetingAtUtc, before the first EF query).
- Non-blocking notes posted on the PR: `ChildrenAsync` and the parent chip do not filter by viewer board access
  (cross-board title/board-name visibility); moves to done/disposal are exempt from the cascade gate.

## Operational trap hit this session
`( npm ci ... ; echo done >> log ) &` inside a `run_in_background` Bash call returns immediately, so the harness
"completed, exit 0" notification is for the subshell, not for npm. A `rm -rf node_modules` while it still runs leaves
a half tree and `tsc` then reports dozens of misleading TS7016/TS2307 (lucide-react, recharts, framer-motion) that
look like PR errors. Wait for the marker line in the log, or run `npm ci` in the foreground. Related:
[[bash-run-in-background-trailing-commands-kills-child]].

Related: [[taskmanager-epics-4011-greenfield-groupby-inert-meeting-tentative-scope]].
