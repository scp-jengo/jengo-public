# JengoMail 5202 - bounce/DSN ingestion refined (follow-up of 5190, PR #69 still OPEN)

Date: 2026-10-09. Board 37 (JengoMail). Task moved backlog -> refined (value 8, effort 8, risk 20, intent_confidence 80).

## What was found
- PR #69 (task 5190, branch feature/5190-durable-send-outbox, OPEN) already ships the READ side of bounces:
  `OutboxQueueItem.BouncedAt/BounceReason`, `SendStatusDto.Bounced/BouncedAt/BounceReason`, the
  `bounced_after_accept` incident rule in `OutboxIncidentReport`, and the `OutboxMessages.Describe` sentence.
  The WRITE side does not exist anywhere (zero hits for mailer-daemon / delivery-status / multipart/report on develop).
- The "send banner says bounced" half of the ask is NOT covered by #69: `bannerKind()` in
  `frontend/src/sendQueue.ts` maps every `smtp_accepted` row to the green 'accepted' kind and ignores `bounced`.
  A ticket that says "banner/status shows X" can be half-done in the parent PR - check the UI state function, not just the DTO.
- The ticket's "only read the headers needed to match" is slightly off for DSNs: the ORIGINAL Message-ID is in the returned
  part of the notice (`message/rfc822` or `text/rfc822-headers` inside multipart/report) or, for plain Postfix-style
  "Undelivered Mail Returned to Sender", in the text body - not in the notice's own headers. The detector must fetch those
  small MIME parts transiently; the persistence rule (only BouncedAt + short reason, no addresses/body) still holds.

## Design decisions baked into the spec (inferred, flagged in the task comment)
- Status stays `smtp_accepted`; `BouncedAt` marks the bounce (matches the #69 incident rule). No new status, no migration.
- Only permanent failures count (Action: failed / 5.x.x); delayed and delivered DSNs are ignored.
- Hook = `MailSyncService.SyncFolderLockedAsync` after `UpsertEnvelopesAsync`, INBOX, new UIDs only, not during backfill,
  best-effort try/catch, and BEFORE `EvaluateInboundAuthAsync`/spam filter: a DSN from MAILER-DAEMON can fail DMARC
  alignment or score as spam and be moved out of the INBOX before a later hook sees it.
- Match scope = the receiving account (AccountId), so a bounce in account A cannot flip a row of account B.
- PR #70 (4026 reconcile) also edits MailSyncService: merge-conflict risk for the implementer.

## Process notes
- The default `gh` login on this host was expired; use another valid GitHub login for read-only PR lookups (never print tokens).
- Sibling 5192 (sent-copy durable status, PR #68) is also open; no scope overlap with 5202.

Related: jengomail-4291-cherry-pick-port-leaves-repos-diverged-..., jengomail-spam-filter-4954-..., the 5199 open-parent-PR insight in insights.jsonl.
