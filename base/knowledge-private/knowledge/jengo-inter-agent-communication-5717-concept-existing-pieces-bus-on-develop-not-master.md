# Inter-Jengo communication API (task 5717): what exists today, and why "done on the board" did not mean "on master"

Task 5717 (JengoWork board 1, concept from meeting U3MC9M, 2026-10-17, seq 97-102): let Jengo instances talk to each other, also from the terminal / Claude Code ("Cloud Code" in the transcript), instead of private WhatsApps. the owner: "Jengo API already has something, but it's not complete, and it's dependent on Jengo." Refined 2026-10-17 to `needs input` with an A/B/C foundation proposal (A = DataDrivenAI event bus, recommended; B = new standalone relay; C = extend AGI `/api/tools`), intent_confidence 60.

## Inventory of "the existing Jengo API" (verified from code and live, 2026-10-17)

- **Jengo AGI `POST /api/agents/{agentId}/chat`** (Program.cs): resumes a run's Claude Code session, one turn per call with a lifetime cap. Behind the dashboard OIDC login, so it is not machine-to-machine, and it addresses a *run*, not a Jengo. This is the "dependent on Jengo" part.
- **Jengo AGI `/api/tools`** (Services/ToolGateway): per-key auth (`X-API-Key` or Bearer), scopes, rate limits, async job polling. Right shape for terminal callers, but only two tools are registered (TradingSignalTool, AnalyzeMeetingTool).
- **Jengo AGI `/api/agent-identities`**: registry of Claude/Codex provider logins and billing mode. Not a messaging identity; do not read the name as one.
- **DataDrivenAI event bus (board 7)**: participants with keys and per-topic permissions (#368), retrying push with dead-letter (#369), cursor pull and subscriptions (#370), approval gate (#373). Not deployed (#367 still planned). The envelope work (#4174: correlation/causation ids, idempotency key, provenance) is PR #39, unmerged.
- Assistant Gateway (board 78): human voice front door, not deployed. Lango (board 64): access-policy plane, MCP gateway deployed but switched off. Jengo Network (board 94): concept/research only (JN-01..04).

## The trap: tasks marked `done` on the board whose code is not on `master`

Local `origin/master` of `C:\projects\datadrivenai` showed `EventBusAuth.cs` with the comment "interim until task 368's real participant model lands" and no Participant class, while #368/#369 sit at `done` on the board. Concluding "marked done but never merged" would have been wrong. The repo's working branch is **`develop`** (26 commits ahead of `master`); `feat/368-participant-identities` and `feat/369-push-delivery` (PR #38) are merged there. Two reasons the first read was incomplete:

1. `git fetch origin` over HTTPS failed with `repository 'https://github.com/owner/datadrivenai.git/' not found` (private repo, no matching credential), so the local refs were stale and had no `develop`.
2. The working remote is the SSH alias: `git ls-remote user@example.com:owner/datadrivenai.git` lists every branch; `git fetch <that url> develop <branch>` then `git merge-base --is-ancestor <branch> <develop>` settles it.

Rule: before writing "predecessor X is not merged", list the remote with the SSH alias, fetch the real default/working branch, and run the ancestor check. A failed `fetch origin` is not a negative result.

## Meeting tooling note

`mcp__jengo-meeting__get_transcript` accepts a **live meeting code** (U3MC9M) and `after=<sequence>` to read only the lines you need. `search_transcript` only covers ended meetings, so it returned no matches for a meeting that was still running. Use the code directly when the task cites a meeting code.

## Refinement ordering that kept a `needs input` task from auto-advancing

Description PUT (no scores) -> `intent_confidence` + `risk` PUT -> needs-input comment (ask line first) -> status PUT `needs input` -> *then* `value`/`effort`/`urgency` PUT. The last PUT's response still showed `needs input`, so the value+effort auto-advance did not fire once the status was already set. Related: jengowork-put-description-value-effort-auto-advances-backlog-to-refined-392.md.

See also: datadrivenai-eventbus-board-repo-and-subsystem-map.md, assistant-gateway-5196-lango-mcp-deployed-but-disabled-agi-key-mint-human-lifted.md.
