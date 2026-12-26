# "Contact form mail not received" — check the real inbox before writing a functional fix

**Task:** 869egbvqp (a client Insights, 2026-08-18), round 4 of an About/Contact flat-pages ticket.

## The trap

A human QA report saying "I submitted the form and got no mail" reads as a functional bug in
the send path (`wp_mail()` broken, SMTP misconfigured, hosting mail blocked). The obvious next
move is to start debugging the transport — check for an SMTP plugin, add logging, look for
`wp_mail_failed` hooks, maybe wire in a real SMTP relay. All of that assumes the reporter was
checking the mailbox the code actually sends to.

## What actually happened

`submit_contact()` emails `get_option('admin_email')` with the submitter's address only set as
`Reply-To`. The live site's `admin_email` (confirmed via `GET /wp-json/wp/v2/settings` with a
vaulted WP application password) was `user@example.com` — Jengo's own monitored mailbox,
completely invisible to the human tester (`[email removed]`) who submitted the form as a
real visitor would.

Checking the real inbox over IMAP (vault credential) settled it in
one read: the tester's own test submission ("test to recieve mail", Reply-To
`[email removed]`) had already arrived at 11:50:37 UTC — a full 5 minutes *before* the
"not received" comment was posted. The backend was never broken. The reporter had no visibility
into the mailbox that actually received it, and the form gives the submitter nothing of their
own to point to (no confirmation email, no persistent receipt) — pure observability gap, not a
functional one. This is the email-specific case of the general pattern in
`ITERATIVE-TESTING-FAILED OBSERVABILITY CHECK` (BuildTodoTaskPrompt item d) — "12,500 tokens ...
this does not show if any pages are imported" — but for email specifically it's provable in one
IMAP read instead of a code audit.

## The technique

Before touching send-path code on a "form doesn't send mail" complaint:
1. Find what recipient address the code actually targets (`get_option('admin_email')`, a hardcoded
   address, an env var) — don't assume it's the address the tester used.
2. If you (or the project) hold real IMAP credentials for that recipient, check the actual inbox
   for the timestamp-correlated message before writing any fix. A message that already arrived,
   even minutes before the "not received" report, proves the transport works and reframes the bug
   entirely.
3. If the transport is confirmed working but the reporter still saw nothing, the fix is
   observability — give the submitter their own proof (a confirmation email, a persistent
   on-page receipt), not a rewrite of the notification path.

## Side-finding: the vault held more credentials for this project than prior notes suggested

Prior memory said "no hosting-panel credential" for this host. That was true for hosting-level
access, but the vault also held separate WP-admin, WP REST application-password and mailbox
credentials for the same project, none of which any prior note referenced. Searching the vault
across project names AND credential names/notes is worth doing before concluding "no credential
exists" — the earlier memory only covered one angle, not the wider project.

## Reuse

Any "the notification email never arrived" complaint on a project where Jengo holds real IMAP
access to the actual configured recipient — check the real inbox first, by timestamp, before
writing a single line of transport-debugging code.

## Round 6 update — a THIRD category this technique alone doesn't catch

The confirmation email this round 4 fix shipped (PR #1107) itself became a fresh testing-failed
report one round later: a team member's real submission genuinely never received it, even though this
exact "check the real inbox" technique — applied to Jengo's own IMAP-accessible mailbox — showed
the mail arriving fine. The reason: Jengo's test mailbox is permissive; a team member's real provider
(Gmail-class) is strict, and the message was failing DKIM (the WordPress test subdomain has no
published DKIM key, only the production apex does). A same-inbox delivery check proves the
transport isn't fully dead, but does NOT prove deliverability to a DIFFERENT, stricter provider —
that requires reading the full headers for the receiving MTA's own authentication verdict, not
just confirming the message exists. See
[[email-sent-but-fails-external-delivery-check-dkim-dns-live]] for the full technique.
