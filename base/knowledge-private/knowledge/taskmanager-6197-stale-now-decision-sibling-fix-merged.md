# TaskManager 6197: a schedule "now" decision went stale because a sibling ticket merged the same fix

Date: 2026-10-21. Board 3 (Jengo Work), schedule backlog lane. Related: task 6144, PR #640, PR #581.

## What happened
- 08:47Z a ticket was filed for 11 red SprintLifecycleApiTests (shipped via the ChatGPT connector, with the claim "full suite passes, so this is filtered-subset lane-id drift").
- 09:18Z the prioritize pass scored it V8/E2/U5/IC85 and verified a two-edit test-only fix locally (23/24). 09:24Z a schedule handler decided NOW.
- 11:40Z PR #640 for a different, older ticket (6144, "Fix 11 stale sprint lifecycle API tests") merged: the same two edits, same file, same 11 test names. 6144 went to done (version 788).
- 16:51Z the owner re-started the schedule lane on 6197. Re-checking found the work already on develop (24/24 green on 7d996ba5). The earlier NOW decision was stale; the right ask was "close as duplicate", not "execute".

## Why neither earlier pass caught it
Both passes looked for PRs that mention 6197 and for overlap on the test file (they found PR #574, an append-only overlap). Neither searched the board for another ticket naming the same failing tests, and 6144 was already in flight when 6197 was filed. A locally verified fix is a signal that a sibling exists, not that the work is free.

## Checks that would have caught it (cheap, in this order)
1. `git log --oneline origin/develop -- <test file>` right before deciding: a commit on the file since the scoring comment is dispositive.
2. Board search for 2-3 of the failing test names (`search_tasks`), not just the title words: 6144 listed all 11 names verbatim.
3. `gh pr list --state all --search "<class name>"` under the <ci-account> token (from `git credential fill`), including MERGED.
4. Re-run the class on a throwaway detached worktree of origin/develop (`dotnet build --no-incremental`, then `dotnet test --no-build --filter ...`); this took about 1 minute for 24 tests.

## Routing for a duplicate whose work already shipped
`schedule backlog` offers only someday / soon / schedule ready / schedule input / schedule approval; `obsolete` is not reachable from there. So the handler asks for the input lane with a one-line ask ("Please close this ticket as a duplicate: its fix already shipped in PR #640") and names the surviving ticket as a title link. Do not schedule it, and do not write scores.

## Handler-outcome endpoint still 404
`report_handler_outcome` (MCP tool) with both the prompt's `dispatch-6197-...` correlation id and `JENGO_RUN_ID` answered 404 ("no handler run on this task has that correlation id"). `get_jengo_run_status` shows the agent running but exposes no newer id. Fallback unchanged: post the outcome as a comment, lead with the ask line so a later move to the input lane passes the `input_summary` gate, do not move the task. Tracked by task 5958.

## Aside
The shared `jengo-knowledge-private` clone is 647 ahead / 2219 behind origin; publish only through a scratch clone (see the 645-commit divergence note).
