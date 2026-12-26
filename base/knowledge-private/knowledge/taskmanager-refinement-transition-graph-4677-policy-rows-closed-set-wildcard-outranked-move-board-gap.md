# TaskManager: refinement transition graph (4677) - what the policy engine does NOT do for you

Task 4677 (parent 4487 Phase 3), PR #251 on <github-org>/taskmanager. The canonical graph
(Next -> Refinement -> Needs Input | Quotation | Refined; Quotation -> Needs Input | Refined;
Needs Input -> Refinement only) is written as `TransitionPolicy` rows by
`Services/RefinementTransitionGraph.cs` and enforced by the one existing layer
(`VerifyGateService.FindPolicyAsync` + `CheckTransitionPolicy`). Four traps found on the way:

## 1. A wildcard "nothing may enter lane X" row is silently outranked
`FindPolicyAsync` ranks: specific-from+specific-to > specific-from+WILDCARD-to > WILDCARD-from+specific-to
> wildcard/wildcard. Every intake/refinement lane already carries a score-gate row on (lane, any),
so a wildcard inbound row `(any -> Needs Input) forbidden` loses to it: `backlog -> needs input`
went straight through in a test. Fix: one SPECIFIC `(lane -> Needs Input)` forbidden row per outside
lane. A wildcard OUTBOUND row `(Needs Input -> any)` is fine (specific-from+wildcard-to ranks above
the rest) and is what makes the closure hold for lanes added later and for cross-board moves.

## 2. Lane deletion turns specific rows into wildcards
`TransitionPolicies.FromSwimlaneId/ToSwimlaneId` are `ON DELETE SET NULL` and null means WILDCARD.
Deleting a lane used to turn `X -> Y forbidden` into `X -> anything forbidden` (both lanes gone =
"everything forbidden") for the whole board. `VerifyGateService.RemovePoliciesForLanesAsync` now
runs before a lane delete and in the template applier. Any new policy-row writer must account for this.

## 3. move-board (cross-board) never consulted workflow policies
Native move, batch transition (`TasksController`), the v2 status PUT (MCP + agents) and the 4488
`InvokeAction` (it ends in `Move`) all call `FindPolicyAsync`; `WorkItemsController.MoveToBoard` did
not, so a task could leave Needs Input by hopping boards. Now checks the source board's rows
(leaving) and the target board's rows (landing); REQUIRES_APPROVAL/REQUIRES_INPUT stay ignored there
(no approval flow on that path). Still not covered: create-in-lane, sprint carry-over, the automated
check revert, and executing an already-approved requires_approval move.

## 4. Seeding by lane NAME must be reconciled, not just seeded
Rows are tagged `[refinement-graph]` in Notes; `ReconcileAsync` inserts missing and deletes stale
marked rows (lane renamed in/out, hub lane gone) and never touches a pair that already has any
non-score-gate row (admin loosened it). It runs on board create, template apply, lane add/rename/delete
and startup. The graph activates only on a board with a lane named `refinement`; edges to lanes the
board lacks are skipped. A survey of all 71 live boards found no refinement/next/quotation lane, so
deploy is a no-op until lanes 4365 (Quotation), 4676/4486 (Next) land.

## Verification pattern that worked
Oracle = hand-copied table of the 7 task edges (not the production graph), every ordered pair of
the five lanes (20) on 3 routes x human/agent; then MUTATION check (disable move-board hunk -> exactly
its test fails; disable seeding -> 29/39 fail). Full suite compared against an unmodified-develop
baseline built in a separate detached worktree - the same 4-5 tests fail on develop (policy-engine
approval tests, MoveBoard DoR), so "N failures" alone proves nothing without the baseline run.

## Session hygiene notes
- A dead prior session's WIP was adopted after 3 stability checks (no file newer than 22 min, full
  `git status` each time). Worktrees share refs: another session's `git fetch` moved `origin/develop`
  mid-session (#252 merged), so re-check `git log HEAD..origin/develop` right before pushing.
- develop's AGENT_PROGRESS.md carries a stray `<<<<<<< HEAD` at ~line 2736 (pre-existing, not mine).
- `vault-api.py credential <project> <id>` prints a `[*] Fetching...` header before the JSON; slice from the first `{`.
