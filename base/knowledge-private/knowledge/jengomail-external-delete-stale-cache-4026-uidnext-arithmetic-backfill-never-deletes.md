---
title: JengoMail stale cache after external IMAP delete/move (4026) - detect via count vs UIDNEXT arithmetic, reconcile with the UID list; a "backfill" never deletes
source: JengoWork task 4026 (board 37), PR #63 <github-org>/jengomail
type: pattern
date_integrated: 2026-09-30
tags: [jengomail, imap, sync, cache, uidnext, uidvalidity, testing-seam]
relevance_to_jengo: Any IMAP-delta-sync cache (JengoMail folders, future mailbox mirrors) has the same blind spot; the detection rule and the fake-server test model are reusable.
---

# External delete/move leaves rows in the JengoMail cache

## Root cause
`MailSyncService` delta-syncs from `UIDNEXT` and only fetches new uids. UIDNEXT rises only on new messages, UIDVALIDITY
only changes on a server reset, so a delete/move by another client changes neither. `MailController` reads the cache
whenever a `SyncState` exists, so the row lived forever (the refresh button runs the same sync, so it did not help).

## Trap in the ticket's own proposed fix
"If MessageCount dropped, set needsBackfill" does not remove anything: the backfill path only **upserts** envelopes.
Stale rows need an explicit delete. (Also: `SyncState.MessageCount` was already being stored - check before adding a column.)

## Detection rule (no extra IMAP call)
`GetFolderStatusAsync` already returns UIDNEXT and the message count. Without removals:
`count == previousMessageCount + (uidNext - previousUidNext)`. If `count` is lower, something left the folder.
A plain "count decreased" check misses a delete plus an arrival in the same interval (count unchanged, UIDNEXT +1);
the arithmetic catches it. False positives (servers that bump UIDNEXT without mail) cost one extra call, once, because the
stored state is then consistent again.

## Reconcile
Only when detected: `GetFolderUidsAsync` (one `SEARCH ALL`, uids only) vs cached uids for that (account, folder);
delete the difference in chunks of 500 (SQLite parameter limit). Do it before upserting new envelopes so you never
delete a row the change tracker still holds. If the UID call fails the folder sync fails and the stored count stays,
so the next tick retries. JengoMail's own move/delete already removes the row optimistically; its next sync does one
harmless reconcile.

## Testing without IMAP
The sync-facing `MailboxService` calls were non-virtual. Making `GetFolderStatusAsync`, `GetEnvelopesBy{Range,Uids}Async`,
`GetFlagsByUidsAsync`, `GetFolderUidsAsync`, `GetMessageBodyAsync` virtual allows a `FakeServerMailbox` that models a folder
(uid set + UIDNEXT + UIDVALIDITY), delivers/removes messages like a server would, and **counts round trips** - which is what
proves "no extra IMAP call while stable". Drive it through the public `MailSyncService.SyncNowAsync`.

## Connections
[[jengomail-cross-folder-conversations-3304-uid-per-folder-replied-semantics-cache-not-imap]] (same cache, uids per folder),
[[jengomail-mailkit-testable-seams-virtual-append-plus-generic-folder-lookup-3468]] (the virtual-seam pattern),
[[jengomail-folders-endpoint-no-cache-fallback-live-verify-1458]].
