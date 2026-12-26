---
title: SQLite/EF Core cannot ORDER BY DateTimeOffset, and can silently fail to translate DateTimeOffset predicates inside compound Where clauses
source: task 1455 (JengoMail board 37, background sync + local cache)
type: pattern
date_integrated: 2026-09-09
tags: [sqlite, efcore, datetimeoffset, query-translation, dotnet, live-verification]
relevance_to_jengo: applies to any .NET+EF Core+SQLite project on the fleet with a DateTimeOffset
  column used in ORDER BY or in a compound Where predicate — confirmed on JengoMail, but the
  underlying EF Core/SQLite provider limitation is project-agnostic.
---

# SQLite/EF Core DateTimeOffset query-translation gaps

## Core Claims
1. `Microsoft.EntityFrameworkCore.Sqlite` throws `System.NotSupportedException: SQLite does not
   support expressions of type 'DateTimeOffset' in ORDER BY clauses` at **request time** (HTTP
   500), not at build/compile time, for any `.OrderBy(x => x.SomeDateTimeOffsetColumn)` — including
   the common `.OrderByDescending(x => x.NullableDate ?? DateTimeOffset.MinValue)` idiom used to
   sort nulls last/first. This is a hard SQLite-provider limitation (SQLite has no native date
   type), not something to work around with syntax tweaks — retarget the ORDER BY entirely.
2. A **compound** `Where` predicate mixing a DateTimeOffset comparison with `&&`/`||` (e.g.
   `!m.BodyLoaded && (m.Date == null || m.Date >= cutoff)`) can fail to translate at all
   ("could not be translated... switch to client evaluation"), even though the exact same
   comparison alone might translate fine. `dotnet build` and any unit test that mocks/bypasses the
   real SQLite provider will NOT catch either failure — only a request against a real SQLite-backed
   DbContext surfaces them.
3. Both failures were only found because this task ran a genuine live end-to-end verification
   (dev-auth bypass + a real IMAP mailbox seeded via the normal `POST /api/accounts` flow, not a
   mocked/stubbed account) rather than stopping at "build is clean, tests would pass if they
   existed." JengoMail has no test project at all — a build-only verification pass would have
   shipped both bugs straight into `review`/`testing`.

## Architecture / Mechanism
Fixes applied (task 1455, `MailCacheService.cs` / `MailSyncService.cs`):
- **ORDER BY**: don't sort by the DateTimeOffset column at all if an equally-valid alternative
  sort key exists. For IMAP-backed data, `Uid` is monotonically increasing in arrival order within
  a folder (per UIDVALIDITY) — sorting by `Uid` descending gives the same practical "newest first"
  order as sorting by `Date` (which is also spoofable via the message's own `Date:` header, so
  `Uid` is arguably more correct anyway), with zero translation risk.
- **Compound Where with a date cutoff**: fetch the smaller, already-bounded candidate set with a
  translatable `Where` (no date comparison), then apply the cutoff filter with a plain LINQ-to-
  Objects `.Where(...)` after `.ToListAsync()`. Safe here because the candidate set is already
  capped by an unrelated condition (e.g. `!BodyLoaded` on a per-folder cache table with a bounded
  backfill size) — don't reach for this if the candidate set could be unbounded.

## Implications for Jengo
- Any JengoMail/other-repo ticket that adds a new `OrderBy`/`Where` touching a `DateTimeOffset` (or
  likely plain `DateTime` with certain LINQ shapes) column on a SQLite-backed EF Core `DbContext`
  should be build-verified AND live-request-verified before claiming done — a clean `dotnet build`
  proves nothing about SQL translation correctness for date columns specifically.
- When no test project exists (true for JengoMail as of this task), the dev-auth-bypass +
  seeded-account pattern from
  [[jengomail-dev-auth-bypass-sqlite-seed-verify]] is the cheapest way to get a real live check —
  and the real IMAP mailbox already documented for email-QA work generally (credentials in the vault, see the user-memory
  `jengo-has-real-inbox-access-for-email-qa-testing`) can be seeded through JengoMail's own
  `POST /api/accounts` (which verifies the real IMAP login itself) for exactly this kind of
  multi-request, real-data verification — not just a fake/unreachable seeded row.

## Connections to Existing Knowledge
- Extends [[jengomail-dev-auth-bypass-sqlite-seed-verify]] (which only covered account-settings
  CRUD UI wiring) to a full background-service + cache read/write feature.
- Resolves the blocker described in
  [[jengomail-board37-roadmap-foundation-task-1455-never-dispatched]] — task 1455 is now
  implemented (PR #11), so 1456/1458/1462/1467/1468's shared foundation exists.

## Actionable Takeaways
- Grep any new EF Core query added against a SQLite `DbContext` for `OrderBy`/`OrderByDescending`
  on a `DateTimeOffset`/`DateTime` property, and for compound `Where` predicates mixing a date
  comparison with `&&`/`||` — both are a live-request test away from an HTTP 500, not just a code
  review away.
- Prefer an integer/monotonic surrogate sort key (a UID, an autoincrement Id, an explicit ticks
  column) over sorting by a date column directly on SQLite when one is available and semantically
  equivalent.
