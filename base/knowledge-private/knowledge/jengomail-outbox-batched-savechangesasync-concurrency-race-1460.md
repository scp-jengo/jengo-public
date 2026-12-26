---
title: Batched SaveChangesAsync in a background queue processor loses the WHOLE batch to one racing external delete
source: JengoMail task 1460 (Send later + undo send), PR #7 review round
type: pattern
date_integrated: 2026-09-09
tags: [ef-core, concurrency, background-service, outbox-pattern, sqlite]
relevance_to_jengo: Jengo implements a lot of "approve now, execute on a timer" queue/outbox
  features across projects (send-later, scheduled posts, delayed retries). This is the specific
  shape of concurrency bug that pattern always risks, and the fix + the verification technique
  are both directly reusable.
---

# Batched SaveChangesAsync in a background queue processor loses the WHOLE batch to one racing external delete

## Core Claims
1. A `BackgroundService` tick that loads N due queue items, mutates them in a loop, and calls
   `SaveChangesAsync()` ONCE after the loop is not atomic per-item — it is atomic per-TICK.
2. If any other code path (an API endpoint's own `ExecuteDeleteAsync`/`ExecuteUpdateAsync`)
   concurrently modifies ONE of those rows between the tick's read and its single save, the
   batched `SaveChangesAsync()` throws `DbUpdateConcurrencyException` for the WHOLE call — not
   just for the one conflicting row.
3. If that exception is only caught by an outer per-tick try/catch that logs and continues (a
   very natural pattern for a resilient background service), every item's in-memory status
   change in that tick is silently discarded, including items that had already succeeded at a
   real side effect (an SMTP send, an API call, a charge).
4. The next tick re-queries by status (still "queued" because nothing was ever persisted) and
   redoes the real side effect — a genuine duplicate action, not a hypothetical.
5. The same mechanism also produces a UX lie: a cancel racing an in-flight item can appear to
   succeed (the API call didn't throw) while the mail/action it "cancelled" was already
   delivered before the conflicting delete rolled back.

## Key Concepts
- **Outbox pattern**: queue table decoupling "user approved this" from "this actually executed",
  used here for send-later + a 30s undo window on every send.
- **Claim-then-act**: the fix. Each item atomically flips a status column (`queued` -> `sending`)
  via a single conditional `ExecuteUpdateAsync` (`WHERE Id = @id AND Status = 'queued'`) BEFORE
  doing the real side effect. Reading `rowsAffected` tells you unambiguously whether you won the
  race; 0 means someone else (a cancel, another tick) already touched it.
- **Per-item persistence**: after claiming, each item gets its OWN `SaveChangesAsync()` call, so
  one item's outcome (success, business-logic failure, or an unlikely late concurrency conflict)
  can never roll back or block a sibling item's outcome in the same tick.

## Architecture / Mechanism
Before (buggy):
```
due = SELECT * WHERE Status='queued' AND DueAt<=now   // tracked entities
foreach item in due:
    send(item)              // real side effect
    item.Status = "sent"    // in-memory only so far
SaveChangesAsync()           // ONE call for the whole batch
```
A concurrent `DELETE WHERE Id=x AND Status='queued'` (the cancel endpoint) on any `item` in
`due` makes the batched save throw for ALL of them.

After (fixed):
```
dueIds = SELECT Id WHERE Status='queued' AND DueAt<=now   // ids only, no tracking needed
foreach id in dueIds:
    claimed = UPDATE SET Status='sending' WHERE Id=id AND Status='queued'   // atomic, 1 statement
    if claimed == 0: continue   // lost the race to a cancel or another tick
    item = load(id); do the real side effect; item.Status = outcome
    SaveChangesAsync()          // per item
```
The cancel endpoint's own delete is `WHERE Id=x AND Status='queued'` — once claimed to
`'sending'`, a racing cancel finds 0 rows and correctly reports "too late", instead of silently
losing a completed send or winning against one that's still in flight.

## Implications for Jengo
Any Jengo-built feature shaped like "approve now, a background ticker executes it later, and
there's a cancel/undo window" (this exact shape recurs: scheduled sends, scheduled social posts,
delayed webhook retries, any "undo window" UX) needs the claim-then-act + per-item-persistence
structure from day one, not just when a reviewer catches the batching bug via a live repro. Read
this before writing the first draft of any new outbox/ticker service, not just when reviewing one.

## Connections to Existing Knowledge
- Same root-cause SHAPE (batched EF Core transaction, one failure discards sibling successes) as
  `ef-migration-full-chain-run-batches-transactions-hides-earlier-fix-on-later-failure.md`
  (a client-platform) — there it was migrations sharing a transaction boundary; here it's a
  background-service tick sharing one `SaveChangesAsync()`. Same lesson: don't assume "ran without
  throwing" or "logged a warning and moved on" means every unit of work in the batch actually
  persisted — check per-unit, not per-batch.
- Verification technique fits the growing `headless-verify-*` pattern family in
  `jengo-system-private/CLAUDE.md`: a throwaway console project (`OutputType=Exe`,
  `<ProjectReference>` to the real Web SDK project) driving the REAL `DbContext`/entity classes
  against a real temp-file SQLite db via `ExecuteUpdateAsync`/`ExecuteDeleteAsync` proves an
  atomic-claim race empirically (`Task.WhenAll` of two claims on the same row, assert exactly one
  wins) — no need to spin up the actual `BackgroundService`, SMTP, or the whole app host. Deleted
  before the final commit, per the established convention for this class of harness.

## Actionable Takeaways
- When building any queue/outbox/ticker service that mutates rows also reachable by a
  user-triggered cancel/delete: claim atomically (`ExecuteUpdateAsync` with a status-guarded
  WHERE clause, check rows-affected) before doing the real side effect, and give each item its
  own `SaveChangesAsync()` — never batch persistence across items whose side effects already
  happened.
- When reviewing this shape of code, look specifically for "loop does real work, one save after
  the loop" — that's the smell, independent of whether a reviewer can immediately construct the
  race by hand.
- When verifying a claimed fix for this class of bug, a live repro against real SQLite via EF
  Core's `ExecuteUpdateAsync`/`ExecuteDeleteAsync` (not a code read, not a unit test with a fake
  DbContext) is cheap and conclusive — `Task.WhenAll` of two concurrent claims on the same row is
  a two-line proof.
