---
title: JengoMail newsletters (task 5480) - the Outbox is proposal-shaped, so bulk sending needs its own recipient table; DMARC p=reject gates the first real send
source: JengoWork task 5480 (board 37, refinement 2026-10-13), meeting ZVGUDK 2026-10-13 14:39-14:40, <github-org>/jengomail origin/develop @ 50a918b
type: discovery
date_integrated: 2026-10-13
tags: [jengomail, newsletter, outbox, bulk-send, unsubscribe, dmarc, deliverability, refinement]
relevance_to_jengo: the implementing agent for 5480 (and any later bulk-mail feature) will otherwise reach for the Outbox and flood the proposals inbox; also records why a one-sentence meeting idea was scored intent_confidence 55
---

# JengoMail newsletters (5480): what the code forces, what is still open

## Core Claims

1. The source was ONE spoken sentence. the owner, 14:39:49: "System for doing newsletters, for instance. Yeah. That could also be part of Jengo Mail ... how does this thing, Mailchimp?" and at 14:40:05 "we can just slowly start making programs for all these kind of things". The rest of that meeting was about mail reliability (send now button, spoofed-warning, spam reporting - tasks 5476-5479). Scope, first audience and volume are inference, hence intent_confidence 55 (the extractor had pre-set value 5 / effort 8 / urgency 3 / intent 75; refinement replaced them with 8 / 21 / 2 / 55, risk 60).
2. The existing Outbox cannot carry a newsletter as-is. `OutboxQueueItem.ProposalId` is a required int and `OutboxService.SendClaimedItemAsync` builds the message from `Proposal.ParametersJson`; an item without a proposal is failed with "Voorstel ontbreekt". One outbox row per recipient therefore means one `send_mail` Proposal per recipient in the proposals inbox. On top of that: the worker claims 25 due items per 10 s tick, `SmtpService.DeliverAsync` opens a new SMTP connection (connect + auth) per message, and every accepted item gets a `SentCopy` APPEND into the Sent folder (`OnAcceptedAsync`). 1,000 recipients would be 1,000 proposals, 1,000 Sent copies and a burst of ~150 mails/minute.
3. Right shape: a campaign-recipient table with its own small worker (per-account hourly cap, connection reuse optional), reusing `SmtpService.BuildMessage` / `DeliverAsync` and the `SmtpDelivery` error classification, and extending `BounceDetector` to look up the recipient row by Message-ID (today it only matches `OutboxQueueItems.MessageId` with status smtp_accepted).
4. Compose is plain text only. `BuildMessage` makes a `TextPart("plain")`; an HTML part exists only when the account has an HTML signature (`ComposeBody` wraps the escaped text in a pre-wrap div). A newsletter needs a real HTML body path.
5. Every controller is behind `MapControllers().RequireAuthorization()`. Anonymous today: `MapBuildInfoEndpoint` and the MCP OAuth endpoints. The unsubscribe endpoints must be mapped like those, outside the controllers. The live host answers publicly (jengomail.a client project.com/api/version returned 200 at commit 02a421f during this session).
6. Deliverability gate: example.com publishes SPF `a mx ip4:<ip> ip6:... include:filter-out.the hosting provider.nl -all`, DMARC `p=reject; sp=reject; adkim=s; aspf=s`, DKIM selector `x` (verified with nslookup 2026-10-13). Sibling task 5477 (own JengoMail mail lands in Spam with "failed DMARC") is still open, so the first real external send is gated on it; the build itself is not.

## Open decision (comment on 5480, reply A or B pending)

A) Send through the owning account's own SMTP with an hourly cap (reuses bounce detection and needs nothing from the owner; the the hosting provider host's send limits are unchecked and complaints hit the real business mailbox). B) A dedicated relay on a subdomain with its own DKIM (best deliverability; needs an account + DNS from the owner and a separate bounce path). Recommendation was A for a first list of a few hundred after 5477.

## Implications for Jengo

- A bulk or fan-out feature on top of a per-item approval/outbox model is a separate pipeline, not a bigger batch of the same one; check what the worker needs per row (here: a parent Proposal) before writing "reuse the outbox" into a spec.
- Compliance items that need a code decision, not just wording: import must never resurrect an unsubscribed/bounced address; unsubscribe must be a token-checked GET page + POST (one-click, RFC 8058) so link scanners cannot unsubscribe people; one mail per recipient (no shared To/Cc); consent source + date stored per subscriber.
- Left out of v1 on purpose: open/click tracking (needs consent under GDPR/ePrivacy, Apple Mail Privacy Protection makes opens unreliable), segments, rich-text editor, MCP/agent sending (a bulk send stays a human click).

## Connections to Existing Knowledge

- `jengomail-scheduled-send-outbox-already-exists-3725.md` (how the outbox is used today)
- `jengomail-dsn-bounce-ingestion-5202-refined-message-id-in-returned-part-banner-ignores-bounced.md` (BounceDetector design to extend)
- `coachingplatform-invitation-email-deliverability-vs-hardfail-1341.md`, `coachingplatform-dkim-fix-blocked-no-dns-credential-in-vault-1341.md` (same domain-auth failure class: strict DMARC; a DNS change needs a human, not an agent)
- `jengomail-agent-scope-must-thread-through-every-tool-not-just-request-boundary-3379.md` (owner scoping; new list/campaign endpoints need the same scoping tests as `OwnershipScopingTests`)

## Actionable Takeaways

- Reading a stale local clone: `git fetch origin` then `git show origin/develop:<path>` / `git grep ... origin/develop` answers code questions without creating a worktree (the local jengomail clone was 86 commits behind).
- `mcp__jengo-meeting__search_transcript` with a quoted phrase returns speaker + timestamp cheaply; `list_meetings` returns ~100 entries and is expensive - search first, then `get_transcript` once for the exact context.
