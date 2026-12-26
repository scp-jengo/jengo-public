---
title: MailKit nested-folder creation must use GetSubfolderAsync/CreateAsync, never a hardcoded "/" path string
source: task 1459 (JengoMail, Auto-reminders + snooze), PR #9
type: pattern
date_integrated: 2026-09-09
tags: [mailkit, imap, jengomail, code-pattern]
relevance_to_jengo: JengoMail creates and resolves IMAP folders across arbitrary third-party mail servers (Gmail, the hosting provider, generic Dovecot/Courier hosts) whose hierarchy delimiter is not guaranteed to be "/"
---

# MailKit nested-folder creation: delimiter-aware, not hardcoded path strings

## Core Claim
`client.GetFolderAsync("Parent/Child", ct)` assumes the server's hierarchy delimiter is
literally `/`. Many IMAP servers (Dovecot with `.`, some Courier configs) use a different
delimiter — a hardcoded `/`-joined path string silently resolves to the wrong folder (or
throws `FolderNotFoundException` for a folder that actually exists under a different
delimiter), with no indication the assumption was ever made.

## Fix Pattern
Build the path by walking `IMailFolder` objects instead of strings:
```csharp
var personal = client.GetFolder(client.PersonalNamespaces[0]);
IMailFolder parent;
try { parent = await personal.GetSubfolderAsync("JengoMail", ct); }
catch (FolderNotFoundException) { parent = await personal.CreateAsync("JengoMail", false, ct)!; }
try { return (await parent.GetSubfolderAsync("Snoozed", ct)).FullName; }
catch (FolderNotFoundException) { return (await parent.CreateAsync("Snoozed", true, ct))!.FullName; }
```
`GetSubfolderAsync`/`CreateAsync` both operate relative to an already-resolved `IMailFolder`
object, so MailKit resolves the real delimiter internally — no string assumption anywhere.

## Where JengoMail already does this correctly (existing precedent, worth reusing)
`MailboxService`'s `FindTrashAsync`/`FindSentFolderAsync` already avoid a *different* class of
non-portability (special-folder naming varies: "Trash"/"Prullenbak"/"INBOX.Trash") by trying
`SpecialFolder.*` first, then a fallback name array via `GetFolderAsync(name)` on TOP-LEVEL
names only (no `/` in any of them, so the delimiter issue never bites there). The bug this
session found is specific to NESTED folder creation (a name genuinely two levels deep), which
none of the existing helpers needed to do before `EnsureSnoozeFolderAsync`.

## Actionable Takeaway
Any future JengoMail feature that creates or resolves a NESTED folder (not just a top-level
special folder) should use the `GetSubfolderAsync`/`CreateAsync` walk above, never a `/`-joined
`GetFolderAsync(fullPath)` call built by string concatenation.
