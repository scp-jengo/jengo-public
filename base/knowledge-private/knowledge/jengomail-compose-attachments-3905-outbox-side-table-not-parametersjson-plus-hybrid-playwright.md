---
title: JengoMail compose attachments (3905) - bytes live in an outbox side table, not ParametersJson; test seams + hybrid real-backend Playwright
source: JengoWork task 3905 (board 37), PR #60 <github-org>/jengomail
type: pattern
date_integrated: 2026-09-30
tags: [jengomail, attachments, outbox, smtp, mimekit, playwright, testing-seam]
relevance_to_jengo: Any future "send something with bytes later" feature in JengoMail (drafts with attachments 4598, forwarding originals) reuses this design; the verification recipe avoids both the full-mock and the no-IMAP dead ends.
---

# JengoMail compose attachments (3905)

## Design that shipped

- `POST /api/proposals/compose-send` takes `attachments: [{fileName, contentType, dataBase64}]`.
  `ComposeAttachments.Decode` is the single validator (10 MB/file, 15 MB total, bad base64, name
  sanitising, content-type normalising - multipart/* can never be an attachment part).
- **Bytes go in a new `OutboxAttachments` table keyed by `ProposalId`, NOT in `Proposal.ParametersJson`.**
  ParametersJson is echoed to the client (compose-send response, proposal lists, the summary
  builder), so base64 there would bloat every list call. It only carries `{fileName,size}` metadata.
- `OutboxService.SendClaimedItemAsync` loads the rows by proposal id at send time and passes them to
  `SmtpService.SendAsync(..., attachments)`. Because the read happens at DueAt, the immediate 30s send
  and a send scheduled days out use the same code. Rows are deleted when the item ends
  (sent/failed) and in `cancel-send`, and after a failed `ExecuteAsync` (e.g. past SendAt), so the
  table only holds bytes for mail still in flight.
- New tables in this repo are added with `CREATE TABLE IF NOT EXISTS` in Program.cs (no EF migrations;
  EnsureCreated no-ops on an existing DB). Verified live: drop the table, restart, it comes back.

## Test seams that made it provable without a mail server

- `SmtpService.SendAsync` = `BuildMessage` (internal static, pure MIME) + `DeliverAsync` (internal
  virtual, the only network step) + `AppendSentCopyAsync`. A subclass overrides `DeliverAsync` and
  captures the `MimeMessage`; `MailboxService.AppendToSentAsync` was already virtual.
- `OutboxService.TickAsync` made internal; a test seeds via the real `ProposalsController.ComposeSend`,
  pushes `OutboxQueueItems.DueAt` into the past, calls `TickAsync`, and asserts on the captured message.
- Mutation check worth repeating: make OutboxService pass `attachments: null` -> exactly the 3
  end-to-end tests fail. Restore afterwards (I used a file backup, not git stash).

## Hybrid verification recipe (better than full page.route mocking)

Run the REAL API (`ASPNETCORE_ENVIRONMENT=Development`, `Data__Dir` scratch dir, own port, dev-auth
cookie via `/api/auth/login`, seed one `MailAccounts` row with `OwnerEmail = jengo@localhost` straight
into SQLite) and serve the built frontend from it (`vite build` writes into `JengoMail.Api/wwwroot`,
gitignored). In Playwright only `page.route()` the IMAP-backed GETs (`/api/accounts/1/folders`,
`/messages`); everything else `route.continue_()`. That exercises the real compose-send endpoint and
lets you read the SQLite rows afterwards. Schedule the send for +2 days so the hosted OutboxService
never touches the fake SMTP host. A seeded fake password like `x` is not a valid DataProtection blob:
an immediate send fails with "cryptographic operation" before any SMTP call - handy for proving the
failed-path cleanup on the real hosted service. Kill the server by the PID `netstat` shows.

## Gotchas met on the way

- The existing SnippetPicker used the **paperclip icon** in the compose toolbar - two paperclips with
  different meanings (and probably part of why the bug reporter believed there was no attach control).
  Swapped it to `MessageSquareText`.
- vitest runs in node here: no `FileReader`. Use `Blob.arrayBuffer()` + chunked `btoa` (also avoids the
  `String.fromCharCode(...bigArray)` argument-limit crash).
- `npm ci` fails on develop (package-lock.json lacks lucide-react 1.49.0) - use
  `npm install --no-package-lock` in a worktree so the lockfile stays untouched.
- The active `gh` account on the host may lack access to a private repo: `gh pr list`
  then returns `[]` silently. Switch to an account that has access (never print the token).
- Save draft cannot carry attachments (IMAP drafts are plain messages; DraftEditor renders attachments
  inert). Disabling the button with a tooltip beat silently dropping files; follow-up filed as 4598.

## Connections

[[jengomail-attachment-download-only-by-design-plus-compose-has-zero-upload-3904]] (the gap this closes),
[[jengomail-scheduled-send-outbox-already-exists-3725]] (the queue reused),
[[jengomail-vite-playwright-full-api-mock-plus-wal-sidecar-copy-3009]] and
[[jengomail-dev-auth-bypass-login-plus-direct-db-account-seed-for-local-verification]] (the two techniques combined),
[[jengomail-no-live-imap-testbed-seed-account-plus-api-level-verification-3725]].
