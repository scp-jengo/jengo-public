---
title: JengoMail Sent copy as a separate durable outcome, and an in-process IMAP/SMTP rig that makes real end-to-end proof possible without a mailbox (task 5192)
source: JengoWork task 5192 (regression of #3468), <github-org>/jengomail PR #68
type: pattern
date_integrated: 2026-10-09
tags: [jengomail, imap, smtp, durability, idempotency, e2e, playwright, verification]
relevance_to_jengo: any "mail sent but X missing / silently failed" ticket in JengoMail, and any JengoMail task that was about to be parked in `feedback` because "there is no test mailbox"
---

# JengoMail Sent copy as a durable outcome + the in-process mail rig

## Core claims

1. **A best-effort side effect that only logs its failure is invisible.** #3468 appended the sent mail to IMAP Sent right after SMTP and swallowed errors. The live build (`ef5653a`, from `/api/version`) already had it, so "Sent is still empty" was not a stale deploy: any APPEND failure left no trace and no recovery. Check `/api/version` against `git merge-base --is-ancestor <old fix> <live sha>` before assuming a deploy gap.
2. **Record the irreversible outcome first, then do the secondary effect idempotently.** SMTP acceptance is irreversible; the Sent copy is not. So `SmtpService.SendAsync` only sends and returns a `SmtpAcceptance` (Message-ID, time, exact MIME bytes, serialized *before* delivery). The caller writes a `SentCopy` row, and a background `SentCopyService` stores it over IMAP with backoff, then `failed` + manual retry. Nothing after acceptance may flip the item to failed or send again; that includes `client.DisconnectAsync` throwing after the server said 250.
3. **A retry that cannot resend is structural, not a flag.** `SentCopyService` has no `SmtpService` dependency, so no code path in it can send.
4. **Idempotency key = Message-ID, set by us.** `BuildMessage` now fixes Message-ID (sender's domain) and a whole-second Date. Store = search Sent for the Message-ID, then APPEND. That one rule covers providers that save their own copy (Gmail/Microsoft), a lost APPEND confirmation, and a connection drop after the server stored it. Track `appendIssued` across `WithClientAsync`'s reconnect-retry so a copy found after our own APPEND is labelled `stored`, not `provider_stored`.
5. **Sent-folder resolution must separate "missing" from "server failed".** Order: special-use `\Sent`, common names, tree scan (`\Sent` attribute or a known leaf name in NL/EN/DE/FR/ES), create `Sent` only if truly absent. A failing LIST must throw on the write path, otherwise the app creates a second Sent folder.
6. **Every send path funnels through two callers**: `OutboxService` (manual, scheduled, draft, proposal, agent, API key, MCP all enqueue a `send_mail` proposal) and `BriefingService`. `grep "SendAsync("` is the audit.

## The rig (this overturns "JengoMail has no test mailbox")

See [[jengomail-no-live-imap-testbed-seed-account-plus-api-level-verification-3725]]: that note is right that no real mailbox is available, but it stops at DB-seeded accounts. This task shows a full live run is possible:

- `JengoMail.Api.Tests/Support/FakeImapServer.cs` is a real TCP IMAP server (LOGIN with a test user, LIST with SPECIAL-USE, CREATE, SUBSCRIBE, SEARCH, APPEND) with hooks `FailNextAppends(n)` and `DropConnectionAfterNextAppends(n)`. MailKit talks to it for real.
- A scratch console project outside the repo links that file, adds a ~60-line plain SMTP listener that captures every message, plus an HTTP `/state` and `/imap/fail-appends?count=N` control API. Nothing leaves localhost.
- Start the real app on a fresh data dir: `ASPNETCORE_ENVIRONMENT=Development ASPNETCORE_URLS=http://<ip-address>:<port> Data__Dir=<dir> dotnet run --no-launch-profile` (dev bypass `Auth:DevUser` = `GET /api/auth/login`). Create the account with `POST /api/accounts` (IMAP login must succeed against the rig), then `PUT /api/accounts/{id}` with `smtpUseSsl: "starttls"` (maps to `StartTlsWhenAvailable`; `"auto"` demands STARTTLS and fails against a plain rig).
- Drive `POST /api/proposals/compose-send`, wait for the 10 s outbox tick (+30 s undo window), then assert on the rig: one SMTP accept, one Sent copy, same Message-ID; refuse APPEND, see the banner, failed retry sends nothing, next retry stores exactly one copy. Playwright for the banner.

## Gotchas hit this session

- `python -I` ignores `PYTHONIOENCODING`; use `sys.stdout.reconfigure(encoding="utf-8")` in the script (a `→` in UI text crashed a cp1252 print after the real work had already succeeded).
- Git Bash `export Logging__LogLevel__Microsoft.EntityFrameworkCore=...` is "not a valid identifier"; with `&&` the app never started and nothing was printed. Use `__` for dots.
- A `( cmd1; cmd2 ) &` subshell inside the Bash tool lost its output files; use `run_in_background` on one plain command.
- `sed '1a ...'` on a Python file with a leading docstring inserts into the docstring, silently.
- Restart the rig *and* the app between e2e runs: leftover outstanding `SentCopy` rows from a half-run make the next run's "exactly one copy" assertions fail for the wrong reason.
- The `info@` provider (Dovecot, delimiter ".") lists `\Sent` on `Sent` but does not advertise SPECIAL-USE before login, so MailKit's special-use lookup may throw `NotSupportedException`; `FolderLookup.ResolveAsync` swallows that and falls back to names. Read-only IMAP LIST was used for this; no APPEND/send on a real mailbox.
- JengoMail todo -> review needs `busy` + a comment after it ([[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]]); this session was another recurrence.

## Connections

- [[jengomail-no-live-imap-testbed-seed-account-plus-api-level-verification-3725]] (extended: a fake IMAP/SMTP rig gives true end-to-end proof)
- [[jengomail-dev-auth-bypass-sqlite-seed-verify]] (dev bypass used for the app launch)
- [[jengomail-4291-cherry-pick-port-leaves-repos-diverged-ancestry-merge-tree-proof-plus-sdk-sha-deploy-traceability]] (`/api/version` is how live was checked)
- Sibling in flight: task 5190 / PR #69 (durable outbox state machine) rewrites `OutboxService` and `SmtpService.SendAsync`; the second PR to merge must keep "accept -> record SentCopy -> mark sent".

## Actionable takeaways

- For "mail sent but missing X": check `/api/version`, then look for a log-only `catch` after an irreversible step.
- Never park a JengoMail task in `feedback` for "no test mailbox" before checking whether the FakeImapServer rig covers the slice.
- Not deployed: live is still `ef5653a`; deploy needs the owner's go. After deploy, send a self-addressed mail from a test account and look in Sent.
