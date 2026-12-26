---
title: "Email genuinely sends but fails external delivery — check DKIM/SPF DNS live before assuming function vs. observability"
source: "Task 869egbvqp round 6, a client Insights, 2026-08-18"
type: discovery
date_integrated: 2026-08-18
tags: [email-deliverability, dkim, dns, wordpress, wp_mail, live-verification, testing-failed-loop]
relevance_to_jengo: "Extends the existing function-vs-observability disambiguation technique with a third category — authentication-based deliverability failure — that a same-inbox IMAP check alone cannot rule out."
---

# Email genuinely sends but fails external delivery — check DKIM/SPF DNS live

## Core Claims

1. "The form doesn't send mail" testing-failed reports collapse into at least THREE distinct
   root causes, not two: (a) a real functional bug in the send path, (b) an observability gap
   (the code sends to a mailbox the reporter can't see —
   [[contact-form-mail-not-received-live-imap-disambiguates-function-vs-observability]]), and
   (c) an **authentication/deliverability gap** — the mail genuinely sends, is accepted by the
   outbound relay, and would show up in a permissive/same-domain-tolerant inbox, but a strict
   receiving provider (Gmail, Outlook) silently spam-folders or drops it because the message
   fails DKIM/SPF/DMARC alignment.
2. Category (c) is invisible to the round-4 technique (check the real IMAP inbox the code
   targets) if the checking inbox itself is permissive — a message that fails DKIM can still
   land cleanly in a lenient mailbox, producing a false "it works" read that doesn't generalize
   to the reporter's actual (stricter) provider.
3. The fix for category (c) is provable via DNS, in seconds, without needing a copy of the
   reporter's actual mailbox: fetch the FULL raw headers (not just From/To/Subject/Date) of the
   test delivery and look for the receiving MTA's own authentication verdict
   (`X-DKIM: status='invalid' reason='pubkey_unavailable'`, `DKIMCheck: ... Spam score`), then
   confirm independently via a live TXT lookup of the exact selector/domain the `DKIM-Signature`
   header names (`d=` + `s=` → `<s>._domainkey.<d>`).

## Key Concepts

- **wp_mail() default From domain**: WordPress's `wp_mail()` defaults the From address to
  `wordpress@<current_site_domain>` unless a `wp_mail_from` filter overrides it. On a staging/
  test subdomain (`test.example.com`), this means outgoing mail is signed and evaluated under
  a domain that may have NO DNS records of its own — SPF/DKIM/DMARC records are not inherited
  from the apex domain by default; a subdomain with zero records of its own is treated as
  having no policy (and a *present-but-invalid* signature, as here, is often scored WORSE than
  no signature — it looks like tampering, not just absence).
- **DKIM selector resolution**: a `DKIM-Signature: d=test.example.com; s=x; ...` header is
  verified by the receiving MTA looking up `x._domainkey.test.example.com` as a DNS TXT record.
  If that record doesn't exist (`NXDOMAIN`), the signature can never validate —
  `reason='pubkey_unavailable'` in mail-relay diagnostic headers is the direct symptom.
- **Hosting-relay auto-DKIM-signing**: many shared-hosting mail relays (confirmed here: the hosting provider.nl)
  automatically DKIM-sign every outgoing message using the sending domain observed in the
  envelope/From header — they do NOT require application-level DKIM configuration, but they
  also can't sign with a valid key for a domain that never published one. This means the fix is
  purely about WHICH domain the mail claims to be from, not about setting up DKIM at all.

## Architecture / Mechanism

1. A human tester submits a live form on a staging subdomain, using their own real (strict)
   mailbox as the recipient.
2. `wp_mail()` fires with From = `wordpress@<staging-subdomain>`.
3. The hosting relay accepts the message and auto-signs it with `d=<staging-subdomain>`.
4. The receiving strict provider looks up the DKIM public key for that exact domain, finds
   nothing published, and either silently drops the message or routes it to spam — with zero
   visible error anywhere in the sending application's logs, because `wp_mail()` itself
   returned `true` (the relay accepted it; deliverability failures downstream of acceptance are
   invisible to the sending code).
5. Meanwhile, an agent's own IMAP-accessible test mailbox (often hosted differently, with looser
   spam policy) receives the exact same broken-DKIM message cleanly, because delivery to a
   permissive server has no bearing on how a strict server treats the same wire-identical
   message.

## Implications for Jengo

- Before writing off a "mail not received" report as fully resolved because "I tested it and it
  arrived," check the FULL headers of the test delivery for the receiving server's own
  authentication verdict, not just presence of the message. A same-inbox test is not equivalent
  to the reporter's actual provider.
- When the site under test runs on a staging/test subdomain of a production domain, always
  suspect DKIM/SPF misalignment first for any "silently doesn't arrive externally" symptom —
  it's a one-command DNS check (`nslookup -q=txt <selector>._domainkey.<domain> <ip-address>`) that
  can save an entire debugging cycle into the wrong layer (retrying the send call, adding
  logging, suspecting the relay is down).
- The fix (`wp_mail_from` / `wp_mail_from_name` filters pinning the From address to a domain
  that DOES have valid DKIM/SPF/DMARC — usually the project's apex production domain) requires
  zero DNS/hosting-panel access, which matters specifically on this project where no
  DirectAdmin/DNS credential exists (see [[a client-test-tls-cert-869ejc16p-refined]]).

## Connections to Existing Knowledge

- Direct sibling/extension of
  [[contact-form-mail-not-received-live-imap-disambiguates-function-vs-observability]] — same
  task (869egbvqp), same underlying "reporter says nothing arrived" symptom shape, but round 4
  was a pure observability gap (wrong inbox) while round 6 is a genuine deliverability defect
  that a same-inbox check alone would have missed if the checking mailbox happened to be
  equally strict.
- Complements the general `ITERATIVE-TESTING-FAILED OBSERVABILITY CHECK` pattern
  (BuildTodoTaskPrompt item d) by naming the specific third bucket ("sent and accepted, but
  fails authentication downstream") that a token-count/row-count style "did it even run" check
  doesn't cover for email specifically.

## Actionable Takeaways

- Add "check DKIM/SPF alignment via DNS" as a standard first move (not a last resort) for any
  "mail doesn't arrive externally, but the send call itself returns success" report on a
  WordPress/PHPMailer stack — before touching the send-path code at all.
- When pinning `wp_mail_from`, prefer a domain independently known to have valid DKIM/DMARC
  (verify with a live TXT lookup) rather than assuming the current site's own domain is fine —
  staging/test subdomains frequently aren't.
