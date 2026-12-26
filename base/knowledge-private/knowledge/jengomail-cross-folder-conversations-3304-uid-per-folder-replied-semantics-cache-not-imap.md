---
title: JengoMail cross-folder conversations (3304) - uids are per folder, "replied" = newest incoming answered, reply detection from the cache not live IMAP
source: JengoWork task 3304 (board 37), PR #62 <github-org>/jengomail (builds on 1456 / PR #20)
type: pattern
date_integrated: 2026-09-30
tags: [jengomail, threading, cache, sent-folder, unread, playwright, seeded-sqlite]
relevance_to_jengo: Any further conversation/thread feature in JengoMail (archiving a whole thread, thread-level actions, search grouping) inherits these constraints; the seeded-DB verification recipe avoids needing IMAP at all.
---

# Cross-folder conversations in JengoMail

## Facts about the codebase that shape any thread change

- `ThreadKey` (task 1456) is a pure function of Message-ID / In-Reply-To / References, so a Sent reply and the Inbox
  mail it answers already get the **same** key. Cross-folder merging is therefore a *query* change, not a keying change.
- MailSyncService caches **every** folder (INBOX each tick, the rest round-robin), so Sent is already in `CachedMessages`.
- **IMAP uids are unique only within a folder.** Anything keyed by `uid` alone (the frontend's `expandedUids`,
  `conversationDetails`, `focusedUid`; `ThreadListItemDto.LastUid` used by swipe/select/drag) silently collides once a
  conversation spans folders (Inbox 5 vs Sent 5). Fix used: key by `folder|uid` on the client, keep `LastUid` = newest
  message *in the viewed folder* (row identity), and add `Folder` to `MessageSummaryDto`.
- SQLite/EF cannot `ORDER BY` a `DateTimeOffset`; the old code sorted by Uid. Cross-folder order needs dates, so sort in
  memory over the (bounded) page of threads, never over the whole mailbox.
- `MailSyncService.UpsertEnvelopesAsync` does not `SaveChanges` - callers do. A test helper that forgets makes every
  test fail with "sequence contains no elements" (looks like a product bug, isn't).

## Design decisions (all disclosed in the PR)

- Page membership/order still comes from the viewed folder (DB-paged); each row is then decorated from ONE extra query over
  all folders for the page's ThreadKeys, selecting only lightweight columns (no BodyText/BodyHtml blobs).
- Excluded from conversations: Trash/Junk/Drafts by leaf folder name (NL+EN), except the folder being viewed.
- Outgoing = Sent folder (names from `FolderLookup.SentFolderNames`) OR From == account address.
- **Row "Replied" = the NEWEST incoming message has a later outgoing message**, not "any incoming was answered":
  in1 -> our reply -> in2 must NOT look replied, that is precisely the misread the ticket exists to end.
- Unread counted over incoming messages only, so a sent copy that lacks `\Seen` never makes a conversation look unread.
- Reply detection from the cached ThreadKey grouping rather than `MailboxService.HasReplyAsync` (a live IMAP header search
  per message = N round trips per list render). The review hint said to reuse HasReplyAsync; deviating was a documented judgment.
- Reply button goes on the newest *incoming* message, otherwise replying from a conversation whose newest message is our own
  Sent reply addresses ourselves.

## Verification recipe (no IMAP needed at all)

Real backend (`Data__Dir` scratch, dev auth) + seed `MailAccounts`, `SyncStates` and `CachedMessages` (with `BodyLoaded=1`
and `BodyText`) straight into SQLite, computing `ThreadKey = "ref:" + strip<>(lowercase(References[0] ?? InReplyTo ?? MessageId))`.
Then the UI reads everything (list, thread, message bodies) from the real cache path; only `/api/accounts/N/folders`
(the sole IMAP-backed call the list needs) is mocked with `page.route()`. Use `channel="msedge"` for Playwright.

## Connections
[[jengomail-threading-messageid-key-plus-partial-mock-verify-1456]] (ThreadKey design + the partial-mock idea this extends),
[[jengomail-threadkey-reconciliation-subject-only-cross-merge-1456]] (why grouping must not over-merge),
[[jengomail-compose-attachments-3905-outbox-side-table-not-parametersjson-plus-hybrid-playwright]] (hybrid verification),
[[jengomail-sent-copy-missing-reuses-existing-append-and-sentfolder-detection-3468]] (Sent-folder naming).
