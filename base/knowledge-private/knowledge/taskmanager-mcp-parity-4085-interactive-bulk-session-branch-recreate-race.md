---
title: TaskManager MCP parity audit (task 4085) - working alongside an interactive bulk session, the deleted-branch re-create race, and how the 38-row matrix missed 6 endpoint groups
source: JengoWork task 4085 (board 3), PRs <github-org>/taskmanager#170 (merged 590d3eb) and #172, 2026-09-24
type: pattern
date_integrated: 2026-09-24
tags: [taskmanager, jengowork, mcp, concurrency, git, parity-audit, verification-recipe, rate-limit]
relevance_to_jengo: an orchestration TODO dispatch can land on a task that the owner's interactive session has bulk-claimed and will ship within minutes; this note records what that looks like, the one git race it produced, and the audit method that found the gaps the first pass left
---

# Task 4085: MCP parity audit next to an interactive bulk session

## Core Claims
1. **An interactive bulk session claims many tasks at once and ships fast.** The session
   `jengo-interactive-fable-20260924` ("implement all todo tasks on boards 1 + 3") posted an
   identical "AGENT WORKING ... PR link follows here" comment on 4084 and 4085 one second apart
   (21:13:28Z / 21:13:29Z), set them `busy`, then worked sequentially: 4085 branch pushed 21:25:47Z,
   PR #170 opened 21:26:18Z, JengoWork comment + `review` + implementation_confidence 21:26:36Z,
   squash-merged with branch deletion 21:36:56Z. The orchestrator still dispatched a TODO session
   for 4085 at 21:24:51Z (assign-on-pickup bumped date_updated). Treat such a claim as "a PR will
   exist within ~15 minutes", not as an abandoned placeholder: do read-only investigation, then
   verify the PR instead of building a competitor.
2. **During that bulk session JengoWork answers HTTP 429 with an empty body** on plain GETs
   (shared `taskmanager` vault key; task and comment reads failed for ~5 minutes). A 429 shows up
   as a JSON parse error on an empty file, not as an `err` body. Do the git/gh-side work while it
   lasts and retry later; never conclude "no comments" from an empty body.
3. **Pushing to a sibling's branch right after its PR merged with branch deletion silently
   re-creates the branch.** `git fetch origin <branch>` printed `couldn't find remote ref` and the
   very next `git push origin <branch>` printed `* [new branch]` - the deleted branch came back
   with the sibling's commit plus mine, and the stacked PR #171 (4083, base = that branch) had
   already been auto-closed by the merge. Recovery that worked: `git checkout -b <new> origin/develop`,
   `git cherry-pick <my sha>` (AGENT_PROGRESS.md conflicted with two newer entries: take `--ours`
   = develop and re-append), push the new branch, open the follow-up PR, then
   `git push origin --delete <re-created branch>`. Rule: before pushing to a branch this session
   did not create, check `gh pr view --json state` and `git ls-remote --heads origin <branch>` in the
   same command as the push; if the PR is MERGED, cherry-pick onto develop instead.
4. **A parity matrix written from memory of the API misses endpoint groups; enumerate the
   attributes.** `for f in Controllers/*.cs: grep -oE '\[Http(Get|Post|Put|Delete|Patch)(\("[^"]*"\))?\]'`
   plus `grep -nE 'Map(Get|Post|Put|Delete)\(' Program.cs` gave the full surface in one call. The
   38-row first pass had no row for `DELETE /api/items/{id}` (hard delete incl. attachment files),
   `POST /api/items/{id}/transition` (move with an admin-human-only `override` of data gates),
   `GET /api/v2/user` / `/api/auth/me` (whoami - relevant to the 4196 service-identity gap),
   presence, the native item twins, and the ClickUp hierarchy shims. It also left the task's own
   "prefer structuredContent" ask undecided (SDK 1.30.0 already supports `registerTool` +
   `outputSchema`; all tools still use legacy `server.tool`) and wrote "follow-up tasks worth
   creating (not ticketed here)" for five "split to a follow-up task" decisions. A decision that
   says "split to task" is only done when the task exists: filed 4226-4232 and linked them from the
   matrix rows.
5. **The 4084 verification recipe reuses across JS-only MCP PRs.** The `taskmanager-4084`
   worktree's `TaskManager.Api/bin/Debug/net10.0` build is a valid backend for any PR that does not
   touch C#; start it with `ASPNETCORE_ENVIRONMENT=Development`, `ASPNETCORE_URLS=http://<ip-address>:<port>`,
   `ConnectionStrings__Default=Data Source=<throwaway>.db` via `Start-Process -PassThru` (PID file,
   targeted stop), seed a Users row (`Subject='agent:x'`, `IsAgent=1`, `Language='en'`, other NOT NULL
   text columns '') and an ApiKeys row (`TokenHash=sha256 hex upper`, `Prefix=token[:10]`), create
   a board from template 1 via `POST /api/boards`, then drive `mcp-server/smoke-stdio.mjs` (from
   #170) with `TASKMANAGER_BASE_URL`/`TASKMANAGER_API_KEY`. Gotcha: `list_tasks` declares
   `board_id` as a zod number - passing `"1"` is a -32602 validation error, not an API error.

## Implications for Jengo
- FRESH-CONCURRENT-DISPATCH's "push a fix to the same branch" is unsafe when the sibling is an
  interactive session mid-stack: it merges within minutes and stacks the next PR on the branch.
  Prefer a docs/tests-only follow-up PR on develop for completeness findings; touch the sibling's
  code files only for a real defect, and never without the merged-state check in claim 3.
- The completeness re-check the task's own "How to review" asks for (matrix vs Controllers) is a
  five-minute attribute grep; do it before trusting any "every gap decided" claim, including my own.

## Connections to Existing Knowledge
- [[taskmanager-mcp-board-tools-4084-put-upsert-http-identity-gap-local-seed]] - the seed recipe
  this session reused, and the first sighting of the same interactive bulk session.
- [[fresh-concurrent-dispatch-open-unmerged-pr-short-circuit]] - the short-circuit applied here;
  this note adds the merged-with-branch-delete race to it.
- [[near-simultaneous-todo-dispatch-both-pass-step0-duplicate-check]] - the general race family.
- [[abandoned-worktree-reuse-reintroduces-cut-scope]] - why promised follow-ups must be filed, not
  left in PR prose.

## Actionable Takeaways
- On a task carrying an "AGENT WORKING" bulk claim: fetch, look for `task/<id>-*` branches and PRs
  every few minutes, verify the PR, and ship only what the PR left undone - as a separate PR.
- Before any push to a branch you did not create: PR state + `ls-remote` in the same command.
- For every "split to a follow-up task" cell in an audit matrix: a ticket ID, or it is not decided.
