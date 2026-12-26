# JengoMail: "no sync attempt recorded since" is a misread of SyncStates (task 6223)

Date: 2026-10-21. Board 3 task 6223 (prioritize lane, scored V8/E5/U8/IC80, landed in schedule backlog).

## What the ticket claimed
One account (a company mailbox, no vault reference set) showed in the live DB: INBOX
`LastSyncAt` 2026-10-20 15:42, `LastSyncError` "The IMAP server has unexpectedly disconnected.", and the
ticket concluded "no sync attempt recorded since, so also none after the 16:35 password reset" and
hypothesised an old stored password.

## What the code says (origin/develop 964e9d5, JengoMail.Api/Services/MailSyncService.cs)
- `ExecuteAsync` ticks every `Sync:IntervalSeconds` (default 60, clamp 30-300) and each tick runs
  `SyncFolderAsync(account, "INBOX")` for EVERY account (`RunTickAsync`).
- `SyncFolderLockedAsync` writes `state.LastSyncError = TruncateError(e.Message)` and saves on every failed
  `GetFolderStatusAsync`, then rethrows. `LastSyncAt` is only set on success.
- So a failing account has `LastSyncAt` frozen at the last success but `LastSyncError` equal to the
  LATEST failed attempt. "unexpectedly disconnected" can be from this minute. The DB has no
  per-attempt timestamp, so the row cannot prove that attempts stopped.

## Why it matters for the diagnosis
- A wrong password in MailKit surfaces as `AuthenticationException` ("authentication failed"), not as
  `ImapProtocolException` ("unexpectedly disconnected"). The disconnect text fits a server-side block
  (BFM / Fail2ban / Dovecot per-IP limit) at least as well as an old stored password. A bad password
  retried every 60 s for a day can itself cause such a block, so the two are linked, not exclusive.
- The vault fallback in `MailboxService.ConnectAndAuthenticateAsync` only runs on
  `AuthenticationException` and only when `VaultRef` is set and `Vault:ApiKey` is configured. That account
  has no VaultRef, so it never self-heals after a rotation; switching it to VaultRef (like the other accounts) is the durable fix.
- `PUT /api/accounts/{id}` (AccountsController.Update) exists, so the change needs an authenticated
  session or API key, not a live-DB write.

## How to apply
- Before trusting "has not synced since X" from SyncStates, read it as "last SUCCESS at X, last error
  text from the latest failed attempt". To see whether attempts continue, read the app log
  ("INBOX-delta van {Email} faalde"), not the table.
- For a JengoMail account stuck on a mailbox whose password was rotated: set VaultRef, trigger a sync,
  then read `LastSyncError`; only if it is still a disconnect look at the mail server side.
- Related: task 6201 (show the sync error / live fallback instead of an empty inbox) would surface this
  error in the UI; see jengomail-false-empty-inbox-first-sync-failure-saved-as-synced-6201.md.
