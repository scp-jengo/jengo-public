# TaskManager 5622 - refuse agents on legacy Sprint Close: refined to option B, option A rests on an unmerged sibling

Task 5622 (board 3, backlog -> refined 2026-10-15, intent_confidence 76, value 8 / effort 3 / urgency 5 / risk 15).

## What the ticket said vs what origin/develop actually had
- Ticket: "Task 5620 closes the same hole for Start/End/Plan (gate Actor is now the real caller)" and option A = run
  `SprintLifecycleService.BlockingFailuresAsync` with `sprintEndReturn` for agent callers.
- Reality: `BlockingFailuresAsync` does not exist on develop (grep: no hit). 5620 is PR #413, OPEN, one commit, only an
  AGENT_PROGRESS.md plan note (5 lines) - no code. The `origin/feature/5620-...` branch diff vs develop was just that file.
- So option A is not "same as End": End does not yet evaluate gates as the calling actor. A would hard-depend on #413
  plus a new helper. Option B (403 for `IamAuthorization.IsAgentUser(HttpContext)` after `RequireFullAccessAsync`) is
  independent of #413, which settled the spec on B.

## Non-obvious scope the ticket missed
- The MCP tool `close_sprint` (`mcp-server/sprint-tools.js`) maps 1:1 onto POST .../close and is how agents actually reach
  it. A REST-only refusal leaves a tool whose description advertises it to agents; update the tool description,
  `mcp-server/README.md` and `docs/mcp-parity.md` to point at `end_sprint`. The mcp test mocks the HTTP reply, so it stays green.
- `RequireFullAccessAsync`'s XML summary claims "closing a sprint runs the normal gates regardless of actor" and Close's own
  comment says "human only" - both stale since 5612/the legacy 4771 "carry-over is a system move" design.
- `IsAgent` on HttpContext is the USER's flag (Program.cs sets `ctx.Items["IsAgent"] = user.IsAgent`), not a transport-level
  "came via API key" bit, so a human's personal API key stays human for this check.
- Existing 5612 tests (`LifecycleCalls_allowFullAccessAgents`, `Sprint_actions_allowFullAccessAgents_butStillRequireFullAccess`)
  never call Close as an agent, so B breaks none of them. Agent test helper = `AgentClientAsync` in SprintLifecycleApiTests.

## Reusable pattern
When a ticket justifies an option by "sibling task N already did X", check the sibling's PR state and diff
(`gh pr view <n> --json files,commits`, via `git credential fill` token for <ci-account>) AND grep the symbol the option names on
`origin/develop`. A WIP plan-only PR makes the sibling's contract aspirational; an option that needs it is not independent.

## Ops note
JengoWork API returned a transient HTTP 503 (IIS "Service Unavailable" HTML) mid-session; it was back within ~30 s. A body that
fails `json.load` right after a good run = check `curl -w %{http_code}` before suspecting the payload.

Related: [[taskmanager-5620-relaxing-a-human-only-guard-leaves-hardcoded-human-actors-sprint-gates-and-transition-events]]
