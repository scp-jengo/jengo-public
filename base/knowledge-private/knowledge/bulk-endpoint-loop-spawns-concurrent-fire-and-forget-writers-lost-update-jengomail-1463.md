---
title: A bulk-action endpoint looping single-item logic turns a rare fire-and-forget race into a guaranteed lost-update
source: JengoMail task 1463, PR #13, review round, 2026-09-09
type: discovery
date_integrated: 2026-09-09
tags: [aspnetcore, ef-core, background-tasks, concurrency, lost-update, bulk-endpoint, code-review]
relevance_to_jengo: recurring shape whenever a "bulk-approve"/"bulk-decide"-style endpoint is bolted onto existing single-item logic that already does an unawaited background continuation per item — the single-item version was only ever safe because a human clicking one decision at a time gave the race a wide, unlikely-to-collide window; a bulk endpoint removes that timing cushion by design
---

# A bulk-action endpoint looping single-item logic turns a rare fire-and-forget race into a guaranteed lost-update

## Core Claims

1. `ProposalsController.DecideOneAsync` (JengoMail) ends with a correctly-scoped
   fire-and-forget continuation: `_ = Task.Run(async () => { using var scope =
   scopeFactory.CreateScope(); ...; await agent.ResumeAfterDecisionAsync(fresh, ct); })`.
   This is NOT the disposed-scope bug (see
   [[aspnetcore-fire-and-forget-task-run-disposed-scoped-dbcontext]]) — it correctly
   creates its own DI scope, so no `ObjectDisposedException` risk.
2. `ResumeAfterDecisionAsync` still has a classic **lost-update** race: it does
   `db.AgentRuns.FindAsync(runId)` → parse `ConversationJson` → append a message →
   run an LLM loop that appends more messages → `SaveChangesAsync()`. The `AgentRun`
   entity has **no concurrency token** (no `[Timestamp]`/`RowVersion` column), so this
   is a plain read-modify-write with no optimistic-concurrency guard at all.
3. Pre-PR, this race required a HUMAN to click "decide" on two different pending
   proposals belonging to the SAME `AgentRunId` within the race's narrow window —
   possible, but unlikely (human reaction time between clicks is normally far longer
   than one EF round-trip).
4. PR #13 added a `BulkApprove` endpoint that iterates every pending proposal for one
   `AgentRunId` in a tight `foreach` and calls `DecideOneAsync` (hence spawns one
   `Task.Run` continuation) per proposal, back-to-back, all from a single HTTP request.
   For any run with 2+ pending proposals — the feature's own stated normal case (a
   daily triage run naturally produces several move/draft/task proposals) — this
   **guarantees** near-simultaneous concurrent resumes against the same `AgentRun` row.
5. The failure is silent and total data loss, not a crash: whichever task's
   `SaveChangesAsync` lands last simply overwrites the `ConversationJson` column with
   its own (incomplete) view of history. The `Task.Run` body's own catch block only
   logs at `Warning` ("resume is best-effort; de run-status toont failures") — nothing
   surfaces the loss to the user or to any test.

## Live reproduction (no LLM key required)

The race is reachable even when the LLM call itself fails immediately (no
`OpenAI:ApiKey` configured) — the outer `try/catch` in `AgentService.RunLoopAsync`
still runs the full read → mutate-local-copy → `SaveChangesAsync` sequence on the
error path, so the lost-update is visible purely from DB state:

1. Started the API locally (`dotnet run`, local dev setup, scratch SQLite data dir,
   no OpenAI key configured).
2. Seeded one `AgentRuns` row + 2 `Proposals` rows (`Status='pending'`,
   `AgentRunId` = that run) directly via `sqlite3`.
3. `POST /api/proposals/bulk-approve {"agentRunId": 1}` → both proposals correctly
   flip to `status=failed` (execution failed, expected — no real mail account
   configured) — the synchronous decide/execute-status-write half of the code path
   is fine.
4. After a few seconds, re-read `AgentRuns.ConversationJson`: it contained only
   **1 of the 2** `"[Systeembericht] Voorstel #N ... is goedgekeurd"` messages. The
   other proposal's decision confirmation (and anything an LLM turn would otherwise
   have done in response to it) is permanently gone from the run's history, with zero
   error anywhere in the response, the logs, or the DB.

```python
# seed
cur.execute("INSERT INTO AgentRuns (Title, Status, ConversationJson, CreatedAt, UpdatedAt) VALUES (?,'waiting_user',?,?,?)", (...))
for i in range(2):
    cur.execute("INSERT INTO Proposals (AgentRunId, ActionType, ParametersJson, SummaryText, Status, CreatedAt) VALUES (?, 'create_jengowork_task', '{}', ?, 'pending', ?)", (...))
```
```bash
curl -X POST http://<ip-address>:5240/api/proposals/bulk-approve -d '{"agentRunId":1}'
# -> {"approved":2, "results":[{"id":1,"status":"failed"},{"id":2,"status":"failed"}]}
# but AgentRuns.ConversationJson afterward only has 1 of the 2 "is goedgekeurd" messages
```

## Key Relations

- `BulkApprove` (`ProposalsController.cs:112-125`) loops pending proposals for one
  `AgentRunId`, calling `DecideOneAsync` per item, synchronously, with no `await`
  between iterations on the spawned background work.
- `DecideOneAsync` (`ProposalsController.cs:128-169`) does its own DB work
  synchronously (proposal status → executed/denied, all fine, all atomic per-proposal)
  then fires `_ = Task.Run(...)` (`:161-169`) — unawaited, so the loop moves
  immediately to the next proposal without waiting for the previous one's background
  resume to even start.
- N such tasks, one per proposal, all targeting `AgentService.ResumeAfterDecisionAsync`
  (`AgentService.cs:189-211`) for the SAME `run.Id`, race on `db.SaveChangesAsync()`
  (`AgentService.cs:265`, `:281`) with no concurrency token on `AgentRun`
  (`Entities.cs:91-100`) to detect or prevent the collision.

## Implications for Jengo

- **Review trigger**: whenever a diff adds a "bulk-X" endpoint that loops an existing
  single-item action, and that single-item action ends with an unawaited background
  continuation writing to a SHARED entity (the parent/run/batch record, not the item
  itself), treat the bulk loop as a *de facto* concurrency stress test the single-item
  code was never designed for — check whether the shared entity has an optimistic
  concurrency token, and if not, whether the background writes can actually overlap.
  A quick live repro (seed 2+ items sharing the parent, hit the bulk endpoint once,
  re-read the parent's mutable JSON/text column) is cheap and definitive — no LLM key
  or browser needed.
- **Fix direction** (not yet applied — this PR was sent to CHANGES REQUESTED): make the
  bulk endpoint resume the same run's decided proposals **sequentially** — `await` each
  `ResumeAfterDecisionAsync` in turn — rather than spawning N independent fire-and-forget
  tasks per request. A per-run `SemaphoreSlim`/lock, or an EF concurrency token with a
  retry-merge loop, would also work but are more invasive than the task's own small scope
  warrants.
- Distinct from, but same general family as,
  [[aspnetcore-fire-and-forget-task-run-disposed-scoped-dbcontext]] — both are
  "fire-and-forget `_ = Task.Run(...)` in an ASP.NET controller" bugs, but one is a
  100%-reproducible disposed-scope crash and this one is a race-dependent (though here,
  practically-guaranteed-by-the-bulk-loop) silent lost-update. Worth checking BOTH
  failure modes whenever auditing `_ = Task.Run` call sites in a .NET repo.

## Actionable Takeaways

- When reviewing any new "bulk-<verb>" endpoint that wraps an existing per-item action,
  explicitly ask: does the per-item action have any unawaited side effect that touches a
  resource shared across items in the same batch (a parent record, an aggregate counter,
  a conversation/log column)? If yes, the bulk loop needs its own coordination — it
  cannot just call the per-item action N times and assume it's still safe.
- A live DB-state repro of a lost-update race doesn't need the race to be probabilistic
  in the test: seed the data, fire ONE bulk request that internally spawns the N
  concurrent writers, and just read back the final state — the bulk endpoint's own
  tight loop does the "make them race" work for you.
