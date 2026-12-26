---
title: JengoMail's folder-list endpoint has no cache fallback - stub it for headless Playwright checks
source: task 1458 (JengoWork board 37, JengoMail, Split Inbox)
type: pattern
date_integrated: 2026-09-11
tags: [jengomail, headless-verification, playwright, dev-auth-bypass, sqlite-seed, mailboxservice]
relevance_to_jengo: extends the existing jengomail-dev-auth-bypass-sqlite-seed-verify.md /
  jengomail-dev-auth-bypass-login-plus-direct-db-account-seed-for-local-verification.md pattern
  with a gap those two didn't cover - the sidebar folder tree itself, which every MailView
  interaction in the app depends on to even select a folder.
---

# JengoMail folder listing always hits live IMAP, even with a cache-populated account

## Core Claims
1. `MailController.Messages` (folder-scoped message list) and `MailController.Message`
   (single message) both check `MailCacheService`'s cache-backed methods first and only fall
   back to live IMAP (`MailboxService.GetMessagesAsync`/`GetMessageAsync`) on a cache miss —
   the whole point of the ticket-1455 fundament.
2. `MailController.Folders` has NO such fallback: it unconditionally calls
   `_mailbox.GetFoldersAsync(account, ct)`, a real live IMAP call, every single time. There is
   no `SyncStates`/`CachedMessages`-equivalent table for the folder LIST itself, only for
   messages within an already-known folder.
3. Practical effect: seeding a `MailAccount` row + `SyncStates` + `CachedMessages` rows
   directly into SQLite (the established dev-auth-bypass verification pattern) is enough to
   make `GET /api/accounts/{id}/messages?folder=INBOX` work perfectly against a fake/
   unreachable IMAP host — but the sidebar folder tree that a real user (and a Playwright
   script driving the UI like one) would click through to reach that folder never renders,
   because `GET /api/accounts/{id}/folders` throws a `SocketException` against the fake host
   with no graceful degradation (an unhandled exception, HTTP 500 with a full stack trace in
   Development mode).

## Architecture / Mechanism
```
GET /api/accounts/{id}/messages?folder=INBOX   -> MailCacheService.TryGetPageAsync (cache) -> 200, fromCache:true
GET /api/accounts/{id}/message?folder=...&uid=  -> MailCacheService.TryGetMessageAsync (cache) -> 200, fromCache:true
GET /api/accounts/{id}/folders                  -> _mailbox.GetFoldersAsync (LIVE IMAP, always) -> 500 if unreachable
```

## Implications for Jengo
Any Playwright/browser-driven verification of `MailView.tsx` that starts from a cold sidebar
(clicking an account to expand it, clicking a folder to select it) needs the folder list to
return something, even against a seeded fake account with no real mailbox behind it. The two
existing dev-auth-bypass knowledge docs cover login + account/message seeding but not this gap
— a session following just those two will get stuck exactly at "click INBOX in the sidebar."

## Connections to Existing Knowledge
Direct extension of `jengomail-dev-auth-bypass-sqlite-seed-verify.md` and
`jengomail-dev-auth-bypass-login-plus-direct-db-account-seed-for-local-verification.md` — same
dev-auth-bypass + direct-SQLite-seed technique family, this is the one additional stub needed
to drive the Mail view's folder sidebar specifically.

## Actionable Takeaways
- Before a Playwright pass on any JengoMail `MailView` feature (tabs, message list, bulk
  actions, drag-and-drop) that needs to reach a folder through the sidebar UI, add a
  `page.route()` stub for `**/api/accounts/{id}/folders` that fulfills with a small hand-built
  `FolderDto[]` JSON array (at minimum an `INBOX` entry with `unread`/`total` matching whatever
  was seeded into `CachedMessages`) — don't assume seeding the DB alone is enough, unlike for
  messages.
- Also seed a `SyncStates` row for the folder being tested, in the SAME transaction/commit as
  the `CachedMessages` rows — a script that inserts `CachedMessages` but forgets `SyncStates`
  (or whose insert fails partway through, as happened here on a first attempt due to a missing
  `BodyLoaded`/other NOT-NULL column) makes `TryGetPageAsync` return null and silently fall
  through to the same live-IMAP crash as the folders endpoint, which looks identical from the
  browser (a stack-trace response) but has a different root cause. Query the seeded tables back
  before running Playwright, don't just trust the insert script exited 0.
- If a future task adds a real cache-backed folder LIST (mirroring `SyncStates`), this whole
  doc becomes obsolete — check whether `MailController.Folders` still calls `_mailbox` directly
  before reusing this stub.

## Update 2026-09-11 (review round, same task): exact stub field names + a second select-binding trap
The frontend `Folder` type (`frontend/src/types.ts`) is `{ fullName, name, parentFullName,
unread, total, attributes }` — matching the backend `FolderDto(FullName, Name,
ParentFullName, Unread, Total, Attributes)` record. A first stub attempt used `displayName`
(a plausible-sounding but wrong field name) and produced a folder row that rendered with an
empty `.folder-name` span (no error, no console warning) because `MailView.tsx` reads
`folder.name`, not `folder.displayName` — silently blank, not broken, easy to misread as a
real bug. Always check the actual `Folder`/`FolderDto` shape before hand-writing a stub, don't
guess field names from the DTO's conceptual purpose.

Second trap, specific to task 1458's Streams admin screen but generalizes to any
`<select>` whose options are built from this same folders stub: `StreamsView.tsx`'s
"Archiveer naar" dropdown populates its `<option>` list from `api.folders(accountId)` and
binds `value={stream.autoArchiveTarget ?? ''}`. If the stub's folder list doesn't happen to
include the exact folder name a seeded stream's `AutoArchiveTarget` points at (e.g. stubbing
only `INBOX` while a stream's target is `"Archief"`), the `<select>` silently shows blank —
correct React/HTML behavior (a controlled `<select>` can't display a value with no matching
`<option>`), but easy to misdiagnose as the PR's own binding being broken. Confirmed: the
identical stream, re-checked after adding an `Archief` entry to the SAME folder stub, showed
`input_value() == "Archief"` correctly. When verifying ANY stream/rule/filter feature whose
UI reads folder names from this stubbed endpoint, include every folder name any seeded
row/entity actually references, not just `INBOX`.
