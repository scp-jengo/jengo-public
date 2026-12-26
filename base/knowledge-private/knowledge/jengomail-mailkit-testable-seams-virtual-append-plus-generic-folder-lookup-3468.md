---
title: JengoMail MailKit unit-test seams — virtual append method + generic folder-lookup helper
source: task 3468 (JengoMail, "Copy sent emails to the IMAP Sent folder after SMTP send")
type: pattern
date_integrated: 2026-09-16
tags: [jengomail, mailkit, testing, dotnet, imap, smtp]
relevance_to_jengo: JengoMail (board 37) has no Moq/mocking library and MailKit's ImapClient/SmtpClient are concrete, network-backed classes with no DI seam — every future SmtpService/MailboxService task (e.g. the 3473-3476 signature-html series, attachment work) hits the same "how do I unit test this without a real mail server" wall this task solved.
---

# JengoMail MailKit unit-test seams

## Core Claims
1. JengoMail.Api.Tests has zero mocking library (no Moq) and MailKit's `ImapClient`/`SmtpClient` are concrete classes instantiated directly (`new ImapClient()`) inside `MailboxService` — there is no DI seam to swap in a fake for the network layer.
2. The existing convention in this test project (`SignatureComposeTests.cs`, precedent already in repo) is to extract pure, network-free logic into `public static` methods and test those directly — not to fake the network.
3. This task extended that convention with two new, reusable seams: (a) a generic `FolderLookup.ResolveAsync<TFolder>` helper that takes plain delegates instead of a concrete `ImapClient`, so the special-use/name-fallback iteration itself is testable with zero MailKit types; (b) marking `MailboxService.AppendToSentAsync` `public virtual`, so a test can subclass `MailboxService` and override just that one IMAP-touching method, leaving the rest of the class (and DI wiring) completely real.

## Key Concepts
- **Delegate-parameterized helper**: instead of `FindSentFolderAsync(ImapClient client, ...)` hardcoding `client.GetFolder(...)`/`client.GetFolderAsync(...)`, extract `FolderLookup.ResolveAsync<TFolder>(Func<TFolder?> trySpecialUse, Func<string, CancellationToken, Task<TFolder>> getByNameAsync, IReadOnlyList<string> nameFallbacks, CancellationToken ct)`. Production code passes real `ImapClient` calls as lambdas; tests pass plain fakes returning `string` or any POCO. No MailKit reference needed in the test at all.
- **Virtual-method stub seam**: `MailboxService` (and `SmtpService`) are registered as DI singletons, not sealed. Making one specific method `virtual` (here: `AppendToSentAsync`) lets a test-only subclass override just that method and record calls / throw on demand, while `services.AddSingleton<MailboxService, StubMailboxService>()` wires the REAL class into every other collaborator (`SmtpService` in this case) unmodified. This tests the caller's error-handling contract ("append failure must never fail the send") without any real IMAP connection.

## Architecture / Mechanism
`SmtpService.SendAsync` calls `AppendSentCopyAsync` (internal, for test visibility via the existing `InternalsVisibleTo("JengoMail.Api.Tests")` in `AssemblyInfo.cs`) after a successful SMTP send; that method wraps `_mailbox.AppendToSentAsync(...)` in try/catch and only logs on failure. Tests exercise `AppendSentCopyAsync` directly against a `StubMailboxService : MailboxService` whose `AppendToSentAsync` override either succeeds or throws — proving the swallow-and-log contract without ever touching a socket.

## Implications for Jengo
- Any future MailboxService/SmtpService task needing new IMAP/SMTP-adjacent test coverage should reach for this same two-part pattern before reaching for a mocking library: (1) extract MailKit-independent pure/generic logic wherever a fallback/decision loop exists, (2) make the one specific network-touching method the test needs to control `virtual` and stub it via a subclass.
- Don't add Moq or another mocking framework to this project for this class of problem — the existing convention (real DI wiring + one virtual seam) is lower-friction and was sufficient here.

## Connections to Existing Knowledge
- Sibling to the general "headless verification without a browser/real backend" pattern family documented at length in `jengo-system-private/CLAUDE.md` (dozens of entries under "Debugging & Testing") — this is the same idea (exercise real code, fake only the one unreachable external dependency) applied specifically to MailKit/JengoMail.
- Builds on `jengomail-dev-auth-bypass-sqlite-seed-verify.md` (task 1497) which established DI-wired real-service testing for JengoMail controllers; this doc adds the network-layer-specific virtual-stub technique for the service layer underneath.

## Actionable Takeaways
- When touching `MailboxService`/`SmtpService` next (e.g. tasks 3473/3474/3475, signature-HTML series), check for an existing `virtual` seam before assuming "there's no way to test this without a real IMAP server."
- If a new IMAP action needs its own test coverage and no virtual seam exists yet for it, add one (`public virtual Task ...`) rather than reaching for Moq — keeps the test project dependency-free.
