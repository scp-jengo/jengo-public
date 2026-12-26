---
title: JengoMail SPF/DKIM/DMARC verification exists but is write-only (task 4483)
---

## Finding

JengoMail already has real SPF/DKIM/DMARC verification built (ticket 3611, PR #39,
commit `50074c1`): `JengoMail.Api/Services/InboundAuth/` contains `InboundAuthService`,
`DmarcEvaluator` (own DNS TXT lookup via `DnsClient`), `DkimAlignmentVerifier` (real
cryptographic verification via MimeKit's `DkimVerifier`), and `AuthResultsSpf` (trusts
the receiving server's own `Authentication-Results`/`Received-SPF` headers rather than
re-implementing SPF).

The result lands in `CachedMessage.AuthResult` (e.g.
`"dmarc=fail from=amazon.com policy=reject dkim=none spf=none"`) but that field is
**write-only**: `MailSyncService.EvaluateInboundAuthAsync` only sets it for newly-synced
INBOX messages, only when the From-domain publishes an enforceable policy, and only when
`MailAccount.InboundAuthPolicy` isn't off. No DTO, controller, or frontend component ever
reads it back. A user has zero visibility into whether a message passed its authenticity
checks, even though the app already computed the answer for some messages.

## Principle

A backlog item asking for a security/trust signal in the UI ("can I see if this email is
legit?") should always be cross-checked against whether the backend already computed that
signal for an unrelated purpose (here: automatic flagging/moving on sync) before assuming
new verification logic needs to be built. The gap is often just "nothing reads this back,"
not "nothing computes this."

## Implications for Jengo

- Before scoping any anti-phishing/sender-trust/email-authenticity feature on JengoMail,
  grep `JengoMail.Api/Services/InboundAuth/` first — reuse `DmarcEvaluator` /
  `DkimAlignmentVerifier` / `AuthResultsSpf` directly rather than re-deriving SPF/DKIM/DMARC
  logic.
- `MailAccount.InboundAuthPolicy` only gates *automatic* flagging/moving behavior at sync
  time — it should not gate a user-triggered, on-demand "show me the checks for this one
  email" feature. Conflating the two would silently hide the panel for any account with the
  policy set to off.
- `CachedMessage.AuthResult` has no columns for Reply-To/Return-Path/X-Originating-IP —
  those need to come from the already-parsed `MimeMessage` headers in
  `MailboxService.GetFullMessageAsync`, not a new DB column, if only shown on demand.

## Connections

- [[jengomail-two-diverged-repos-owner-vs-<github-org>-rescue-pr2-merged-4184]]
- Task 4483 (JengoWork board 37): "Add expandable sender-details panel with SPF/DKIM/DMARC
  checks to the email view"
- [[jengomail-sender-auth-panel-4483-pr57-partial-implementation]] — 2026-09-30 review: PR #57
  only piped the already-cached AuthResult through, skipping the on-demand path and
  Reply-To/Return-Path this note called out as the actual gap. Sent back to todo.
