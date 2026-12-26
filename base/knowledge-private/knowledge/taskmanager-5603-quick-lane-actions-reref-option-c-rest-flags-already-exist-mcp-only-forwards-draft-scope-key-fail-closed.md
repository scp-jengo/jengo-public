# TaskManager 5603 - quick lane actions via API/MCP, re-refined after the owner chose option C (2026-10-15)

**Task:** JengoWork 5603 (board 3). First pass posted an A/B/C decision proposal (B recommended) and went to needs input; the owner replied a bare "C". The orchestrator put the task back in backlog, so the next BACKLOG dispatch is a RE-refinement: read the human's answer, widen the spec, do not redo the investigation from scratch.

## Findings worth keeping (verified on origin/develop 1ada851)

- **The REST side of "option C" already existed.** `WorkItemsController.ActionRequest` carries `Override, AcknowledgeOutstanding, SkipAhead, HumanAcceptance`, and `InvokeAction` enforces them. Only the MCP `invoke_action` tool dropped them (it sends targetSwimlaneId + comment only, "never override"). So "give a human-keyed connector skip-ahead / sign-off" is a forwarding change plus tests, not new server authority. Check the controller record before sizing a "new capability" ticket.
- **Agent keys gain nothing from the extra flags**: human_acceptance is refused 403 for agent keys (`IamAuthorization.MaySignOff` -> `CheckHumanAcceptanceWrite`), skip-ahead is only computed `!actor.IsAgent`, and `ParentCompletionGate` only fires on entering a Done-role lane, which agents cannot reach. The spec therefore says "agent key with the flags gains nothing" and asks for a test, instead of adding client-side gating.
- **"Back to draft" is not a catalog action because draft is exempt from `BackwardTransitionMap`** (`StepOf` = null for draft / custom lanes). A human is never limited by AllowedTransitions (`CheckAllowedTransitions` returns null for humans); an agent only reaches draft where the lane's `AllowedTransitionsJson` lists it. A new `draft` catalog action with target `["draft"]` therefore reuses the Move gates with no new rule.
- **Scoped API keys (task 5304) interplay:** `WorkflowActionScopes.DeriveActionKey` fails CLOSED for draft today. Adding a catalog entry named `draft` makes it derivable and grantable as a scope key; scoped keys still cannot move to draft unless explicitly granted. Name this in the technical notes so the implementer adds the key deliberately.
- `GET /api/human-view` (all accessible boards, filters boardIds/assigneeId/dueBefore/dueAfter/column) and `/api/boards/{id}/human-view` are access-filtered and read-only, so an MCP read tool needs no new server code.
- Develop moved 372 commits since the first pass's sha (4412a40); `git fetch` + `git show origin/develop:<path>` on the base clone is enough for read-only analysis (no worktree needed for a refinement).

## Process notes

- Description hard cap 2485 chars: a C-scope spec with five Done-when items first came out at ~3100; trimming took 6 passes. Draft against the cap from the start (count with python, ASCII only).
- Scores set honestly for the new scope: effort 5 -> 8, risk 15 -> 30 (a human-keyed AI connector may now confirm skips/sign-offs; marginal exposure small because `update_task` already exposes human_acceptance), intent_confidence 50 -> 80 (the "C" answer resolved both open doubts).
- A single PUT with description + value + effort + urgency + risk + intent_confidence did NOT auto-advance the status (as documented); an explicit `status: refined` PUT afterward worked with no gate.

Related: [[taskmanager-5603-quick-lane-actions-already-in-rest-mcp-needs-input-abc-scope]] (first pass), task 4769 (generic MCP action tools), task 5276 (skip-ahead), task 5304 (scoped keys).
