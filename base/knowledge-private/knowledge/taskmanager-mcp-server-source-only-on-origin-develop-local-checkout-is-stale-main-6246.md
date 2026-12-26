# TaskManager MCP tool text lives in mcp-server/ on origin/develop; the local checkout is a stale main (task 6246)

**Date:** 2026-10-22 | **Task:** 6246 (tool gap: update_task rejects calls without review_confidence) | **Level:** 2

## What happened
Three handler passes in a row (prioritize, schedule ready, schedule backlog) searched the local `C:\projects\taskmanager` working tree plus jengo-mcp and jengo-agi for the Jengo Work connector's tool text ("Review confidence 0-100", "lets one call set missing scores AND move") and found nothing. They concluded the text lives outside our repos and wrote a "park in someday if it is owned elsewhere" fallback into the task.

It was in our repo all along: `mcp-server/index.js` in <github-org>/taskmanager (the connector's MCP server, `update_task` ~L988, `update_task_status` ~L1048, 422 relay in `api()` ~L156). The local checkout is an old `main` without the `mcp-server/` directory, so a working-tree grep there is a false negative.

## Rule
- Before claiming "code X is not in repo Y", run `git fetch origin develop` and `git grep -n <phrase> origin/develop -- .` (also `origin/main`). A working-tree grep only proves what the checked-out branch contains.
- TaskManager: MCP tool descriptions, param descriptions and gate-error wording are all in `mcp-server/index.js`; gate rules are in `TaskManager.Api/Services/VerifyGateService.cs` (`CheckScores`). The MCP server is a separate Node service (own tests: `cd mcp-server && node --test`, pattern `test/quote-validity.test.mjs` for description asserts).
- Deploying the text change = redeploying the MCP service; connector clients may need a reconnect to see new tool text.

## Related finding in the same file
`update_task_status` cannot carry score fields but a score-gate 422 from it gets the default hint "Set the missing field(s) in the same call" (`opts.gateHint` exists but is only used by `invoke_action` / `report_handler_outcome`). A schema cannot express "required when status is a testing lane", so lane-conditional requirements belong in the tool description plus a tool-specific gate hint.

## Handler-outcome plumbing (same session)
`report_handler_outcome` with the prompt's run id -> 404; with the only `sh-` id in the activity log (a COMPLETED earlier lane's dispatch) -> 409 "already completed". No new `dispatched` event for the refinement-backlog run = no live handler run; outcome posted as a comment, task not moved. Same pattern as the earlier handler-outcome 404 notes (6251, 5958).

## Cross-links
- passwordmanager-refinement-filed-bug-already-fixed-stale-checkout-tests-only-followup-3932.md (same stale-checkout trap, other repo)
- taskmanager-mcp-actions-4769-premise-endpoints-only-on-unmerged-4488-branch.md (MCP work lives on non-main branches)
