---
title: "EF Core identity map, 5th polarity: a same-batch reconciliation query can return a row already mutated by an earlier item in the same loop, breaking a prefix-slice assumption"
source: task 1456 (JengoMail board 37), PR #20, review round 3
type: pattern
date_integrated: 2026-09-17
tags: [ef-core, entity-framework, identity-map, review-checklist, jengomail, production-bug]
relevance_to_jengo: any review of a diff that reconciles/migrates rows via a DB query INSIDE a per-item batch loop, before a single deferred SaveChanges — not just test code.
---

# EF Core identity map, 5th polarity: a same-batch reconciliation query observes an earlier item's own uncommitted mutation

## Core Claim

`ef-identity-map-captured-reference-mutated-in-place-1331.md` and
`ef-inmemory-test-seed-via-root-context-masks-service-scope-update.md` already catalog four
polarities of EF Core's identity-map surprise, all in **test** code holding a long-lived
DbContext. This is a fifth polarity, and it is a **production** bug, reachable from ordinary
per-request/per-sync-tick scoped DbContext usage — triggered purely by batch size (N>1 items in
one call), not by any test-harness peculiarity.

## Symptom (confirmed this session, task 1456, JengoMail PR #20)

`MailSyncService.UpsertEnvelopesAsync` iterates a list of incoming items in one loop, deferring
`SaveChangesAsync` until after the whole loop. Per item it calls
`ReconcileStaleFallbackThreadKeyAsync`, which:

```csharp
var subjectPrefix = "subj:" + MailCacheService.NormalizeThreadKey(subject) + "|";
var staleRows = await db.CachedMessages
    .Where(m => m.AccountId == accountId && m.Folder == folder && m.ThreadKey.StartsWith(subjectPrefix))
    .ToListAsync(ct);
foreach (var row in staleRows)
{
    var staleDomain = row.ThreadKey[subjectPrefix.Length..];   // unconditional slice
    if (participantDomains.Contains(staleDomain))
        row.ThreadKey = threadKey;                              // migrate in-memory, unsaved
}
```

Two replies to the SAME previously-stale-keyed thread arriving in ONE sync batch (a real,
supported scenario in this app — it has its own catch-up/"deep sweep" sync for backlogs) crash
with `ArgumentOutOfRangeException` on the slice. Reproduced live with a throwaway xUnit test
feeding two items into one `UpsertEnvelopesAsync` call.

## Why it happens

1. Item A's iteration queries `db.CachedMessages.Where(...StartsWith(subjectPrefix))`. SQL runs
   against the DATABASE (nothing saved yet), finds row R still holding its old `"subj:...|domain"`
   value, and EF starts tracking it. Item A's code then sets `row.ThreadKey = "ref:X"` in memory —
   unsaved.
2. Item B's iteration (later in the SAME loop, same DbContext, same unsaved batch) runs the exact
   same query. The SQL still matches row R (the DB column hasn't changed — nothing was saved
   between items). But EF Core's identity map resolves by primary key: since row R is ALREADY
   tracked in this context, EF discards the freshly-queried column values and hands back the
   SAME tracked C# instance — with its CURRENT in-memory state (`ThreadKey == "ref:X"`), not the
   value the SQL WHERE clause actually matched on.
3. Item B's code then blindly assumes `row.ThreadKey` still starts with `subjectPrefix` (that's
   the whole reason the query returned it) and does `row.ThreadKey[subjectPrefix.Length..]`. It
   doesn't — `"ref:X"` is frequently shorter than `"subj:<subject>|<domain>"` — so the slice
   throws.

The bug is invisible to any test that only ever calls the write path with **one** item per batch,
which is exactly how all of PR #20's own 38 tests (all passing) were written — none constructed a
batch of 2+ items that both resolve to the same reconciliation target.

## Fix

Don't trust that a row returned by the query still satisfies the predicate the query was written
to guarantee — re-check it explicitly, since another iteration in the same unsaved batch may have
already mutated the tracked instance out from under that assumption:

```csharp
foreach (var row in staleRows)
{
    if (!row.ThreadKey.StartsWith(subjectPrefix, StringComparison.Ordinal)) continue; // already migrated earlier in this same batch
    var staleDomain = row.ThreadKey[subjectPrefix.Length..];
    if (participantDomains.Contains(staleDomain))
        row.ThreadKey = threadKey;
}
```

## Implications for Jengo (review checklist)

Whenever a diff's write path does read-modify-write on MULTIPLE items in a single
SaveChanges-deferred loop, AND uses a DB query (not a fully self-contained, pre-fetched-once
batch) to find candidate rows to reconcile/migrate/backfill INSIDE that per-item loop, check
whether two items in the same batch can plausibly target the SAME candidate row (e.g. two
messages in the same conversation, two records sharing the same natural key). If so:
- A per-item unit test (call the method with a list of exactly 1 item) proves nothing about this
  path — it structurally cannot exercise the second-iteration-sees-first-iteration's-write case.
- Verify live with a throwaway test that feeds 2+ such items into ONE call, not two separate
  calls each with 1 item.
- Any code inside the per-item loop that assumes a query result still satisfies the query's own
  WHERE-clause shape (a string prefix, a status enum value the loop itself can change, an FK not
  yet reassigned) is suspect — re-derive/re-check that assumption from the actual in-memory value,
  don't trust "the SQL matched it so it must still look like that."

## Connections to Existing Knowledge

- [[ef-identity-map-captured-reference-mutated-in-place-1331]] — 4th polarity (test code, captured
  reference observes a later mutation through a differently-named variable).
- `ef-inmemory-test-seed-via-root-context-masks-service-scope-update.md` — polarities #1-3, the
  original catalog this and the 4th-polarity doc build on.
- Distinguishing factor from all four prior polarities: this one needs no test-harness peculiarity
  (no long-lived DbContext held across test methods) — it fires in completely ordinary
  per-request/per-tick scoped DbContext production code, purely from processing >1 related item
  in one batch.

## Actionable Takeaway

Added as a new numbered check to the JengoAGI review-dispatch prompt
(`Services/AgentCoordinator.cs`, `BuildReviewTaskPrompt`) — see harness-evolution.log.md — so
future review sessions look for this shape (query-inside-a-per-item-loop + unconditional
assumption about the returned row's shape) before trusting a PR's own single-item-per-batch test
coverage as proof the reconciliation logic is safe.
