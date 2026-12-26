---
title: JengoMail never copies sent mail to IMAP Sent - fix reuses two pieces of infra that already exist
source: Task 3468 (JengoMail board 37, backlog refinement), 2026-09-15
type: pattern
date_integrated: 2026-09-15
tags: [jengomail, imap, smtp, mailkit, refinement, code-pattern]
relevance_to_jengo: prevents re-investigating this gap's scope on the eventual TODO-dispatch for task 3468, and is a reusable "check for existing precedent before scoping a fix as bigger than it is" case
---

# JengoMail: SmtpService.SendAsync never touches IMAP - sent mail has no Sent-folder copy

## Core Claims

1. `SmtpService.SendAsync` (`JengoMail.Api/Services/SmtpService.cs:60-77`) only does an SMTP
   send (`MailKit.Net.Smtp.SmtpClient`) - zero IMAP interaction. Confirmed live 2026-09-15: a real
   invoice email sent to a client never appeared in the account's IMAP Sent folder, in JengoMail or
   any other IMAP client on the same account.
2. Both pieces of infra a fix needs already exist and were built for other features:
   - `MailboxService.FindSentFolderAsync` (`MailboxService.cs:730-743`, private static) already
     does exactly the special-use-flag + name-fallback Sent-folder detection this ticket asks
     for - built for reading (contact history, style-profile sampling), never used for writing.
   - `MailboxService.SaveDraftAsync` (`MailboxService.cs:522-561`) is the existing precedent for
     `IMailFolder.AppendAsync` (used for Drafts, `MessageFlags.Draft | Seen`) - the same
     mechanism, pointed at Sent with `MessageFlags.Seen` instead, is the fix.
3. `SmtpService.SendAsync` has two callers sharing one code path: `OutboxService.SendClaimedItemAsync`
   (`OutboxService.cs:100`, the normal Outbox send) and `BriefingService.cs:336` (automated
   morning-briefing emails) - fixing at the `SmtpService` layer covers both for free.
4. `SmtpService` already depends on `MailboxService` (currently only for `Unprotect`), so wiring
   an append call through it doesn't need a new dependency.
5. No test today exercises `SmtpService.SendAsync` or Sent-folder append against a real or mocked
   IMAP/SMTP server (`JengoMail.Api.Tests/DraftSendTests.cs` explicitly documents that the Outbox
   test path never invokes `SmtpService`/`MailboxService`) - this is genuinely new test territory,
   not just a missing assertion on an existing test.

## Implications for Jengo

Before scoping ANY JengoMail ticket that touches folder detection or IMAP writes, check
`MailboxService.cs` for an existing `Find*FolderAsync`/`*Async` method first - this repo already
has three of these pairs (Drafts, Trash via `FindTrashAsync`, and now this Sent case), and each
new one so far has turned out to be "wire existing detection + existing append together", not
"build detection from scratch." Reusing existing infra changed this ticket's estimated blast
radius from "new subsystem" to a 2-4 file backend change (effort 5, not higher).

## Connections to Existing Knowledge

- [[jengomail-mailkit-delimiter-aware-nested-folder-creation-1459]] - documents
  `FindSentFolderAsync`'s special-use + name-fallback pattern (there, cited as existing
  precedent for a different nested-folder-creation bug; here, it's the piece this ticket reuses
  directly for writing instead of just reading).
- [[jengomail-drafts-folder-read-only-no-send-path-3009]] - documents `SaveDraftAsync`'s
  `IMailFolder.AppendAsync` pattern as the precedent for the Drafts send feature; same mechanism
  is the template for this fix.

## Actionable Takeaways

- When implementing task 3468: expose `FindSentFolderAsync` beyond `MailboxService`-internal use
  (or add a public wrapper), add an `AppendAsync`-style method mirroring `SaveDraftAsync` with
  `MessageFlags.Seen`, and call it from `SmtpService.SendAsync` after a successful SMTP send -
  logging (not throwing) on APPEND failure so an already-delivered email is never reported as
  failed.
- New MailKit-mocked test coverage is needed since none exists for this path - budget for that
  in the implementation, not just the append call itself.
