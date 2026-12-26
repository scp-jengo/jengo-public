---
title: JengoMail - any table keyed by (folder, uid) must be purged in the UIDVALIDITY-reset branch of the sync (found in review of the AI spam check, 4960)
source: JengoWork task 4960 (board 37), PR #66 <github-org>/jengomail, review 2026-10-07
type: pattern
date_integrated: 2026-10-07
tags: [jengomail, imap, uidvalidity, cache, review, spam]
relevance_to_jengo: Every new per-message side table in JengoMail (verdicts, summaries, embeddings, flags) has the same trap; the check is one grep.
---

# The trap

`MailSyncService.SyncFolderLockedAsync` handles a server-side UIDVALIDITY change by deleting that folder's
`CachedMessages` and rebuilding. Anything else keyed by `(AccountId, Folder, Uid)` is NOT cleaned up by that
branch. IMAP UIDs restart after a reset, so old rows silently attach to unrelated new messages.

PR #66 (optional AI spam check) added `SpamAiVerdicts` as a cache of "this message was judged spam / outreach /
fine". Build, 424 tests and the PR's own fake-LLM tests were all green, because none of them models a UID reset.
After a reset, a stale `spam` verdict at uid 17 would be applied to whatever new message got uid 17 (shown as an
AI reason in suggest mode, moved to Spam/Outreach in move mode). Nothing is deleted from the server, so it is
recoverable, but it is wrong and invisible.

# The check (for reviewers and implementers)

When a diff adds a table or cache keyed by folder+uid: grep `SyncFolderLockedAsync` (the `UidValidity !=` branch)
and confirm the new table is deleted there too. `ExternalDeleteSyncTests.ServerReset_UidValidityChange_*` is the
test model: seed a row for INBOX uid X and one for another folder, flip `UidValidity` on the fake server, sync,
assert only the other folder's row survives. Verify the test FAILS without the fix.

`EmbeddingIndexService` already drops its index on UIDVALIDITY change; the verdict cache was the second table
that needed it. Table-per-account cleanup on account delete is a separate, pre-existing convention (no FKs on
the raw-SQL self-heal tables, e.g. `SenderListEntries`), not part of this finding.

# Related

- [[jengomail-external-delete-stale-cache-4026-uidnext-arithmetic-backfill-never-deletes]] (same sync method, same fake-server test harness)
- [[jengomail-spam-phase2-4960-refined-cold-outreach-scores-zero-grey-band-cannot-see-it-new-folder-is-auto-ham]] (the task this came from)
