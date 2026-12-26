---
title: A marketing/growth backlog ticket can be a real-money + external-outreach gate, not a code decision gate — draft the agent-doable parts, route the spend/send parts to needs input
source: ClickUp task 869eftvcg (a client project, "[SEO Stap 4] Linkbuilding + Google Ads")
type: pattern
date_integrated: 2026-08-09
tags: [orchestration, human-in-the-loop, refinement, needs-input, marketing, budget-gate, outbound-email-gate]
relevance_to_jengo: fourth variant of the pre-implementation human go-ahead gate family — none of the existing three (multi-option product decision, third-party OAuth access, pure business/architecture decision) name recurring real-money spend or brand-outreach authorization as the trigger
---

# Marketing/growth tickets need a budget+outreach gate, distinct from the existing decision gates

## Core Claims

1. Not every backlog ticket on a repo-mapped ClickUp list is a code change. Some (SEO linkbuilding,
   paid-ads campaigns, PR/press outreach) are marketing operations whose "Done when" is a real-world
   outcome (backlinks live, ad traffic delivered) rather than an observable app behavior.
2. These tickets can still have a genuinely agent-doable core: research (candidate lists, DA
   estimates), drafting (outreach email copy, ad campaign structure/keywords/budget split). That
   work should be specified normally in Done-when, not skipped.
3. But two actions inside this class are structurally identical to gates Jengo already respects
   elsewhere and must NOT be executed autonomously during refinement or a later TODO pass:
   - **Recurring real-money spend** (a Google Ads budget, any paid campaign) requires an account +
     payment method + explicit sign-off on the ongoing cost. An agent creating/funding this account
     or launching a live campaign is the marketing-budget equivalent of a live-prod-correctness call
     — not something to decide alone (mirrors CLAUDE.md's Zero-Tolerance framing for irreversible/
     shared-impact actions).
   - **Sending outreach to external third parties on behalf of the brand** (government bodies,
     press, bloggers) is exactly the case the outbound-email send gate exists for — draft only,
     the owner sends. See `[[jengo-outbound-email-send-gate]]`-style memory: never auto-send
     client-facing/external-facing email.
4. Verify before asking: a vault search for the relevant account/credential (`vault-api.py search
   "google ads"`) costing one tool call turns "does an account exist?" from an open question into
   evidence the comment can cite. On 869eftvcg it returned 0 results, confirming no Ads account
   existed anywhere in either vault.
5. Disposition: write the full Definition of Ready (Problem/Solution/Done-when/How to test/How to
   review/Technical notes) including the agent-doable research+draft deliverables as real checkable
   Done-when items — do not shrink the ticket to "ask the owner." Name the two-part gate explicitly in
   Technical notes, post ONE comment stating exactly what confirmation is needed, then route to
   `needs input` instead of `refined`.

## Key Concepts

**Budget+outreach gate** — the fourth variant of the pre-implementation-human-go-ahead family. Unlike
the multi-option product-decision gate (pitfall #162, `[[todo-task-own-dod-requires-pre-implementation-human-goahead]]`)
where the *entire* ticket is blocked on a choice, this variant has real agent-doable Done-when items
(research, drafts, plans) alongside the gated items (spend, send) — refine the whole thing, gate only
the two actions.

## Implications for Jengo

- When a backlog ticket's Done-when criteria are external-world outcomes (backlinks, ad traffic,
  press coverage) achieved via (a) spending real recurring money or (b) contacting external parties
  under the brand's name, split Done-when into agent-doable prep (list/draft/plan — refine normally)
  and human-gated launch (spend/send — name as an explicit Done-when item requiring the owner's
  sign-off, and as the open question in the routing comment).
- Don't silently drop the ticket's original outcome-KPIs (e.g. "20 backlinks," "500 visitors/month")
  — they're real success metrics, just not something a single refinement/implementation session can
  close. Keep them visible (e.g. in Problem/Solution framing) without making them a session-closeable
  Done-when checkbox.
- Check vault for existing account/credentials before asking the human "do we have X account" —
  either confirms the gate is real (0 results) or dissolves it entirely (found working credentials).

## Connections to Existing Knowledge

- Sibling gate shapes on the same family tree: multi-option product decision
  (`todo-task-own-dod-requires-pre-implementation-human-goahead.md`, pitfall #162's
  `refinement-decision-only-ticket-route-to-needs-input.md`), third-party OAuth API access
  (`refinement-external-third-party-oauth-api-access-gate.md`). This doc adds: recurring real-money
  budget commitment + external brand-outreach authorization.
- Uses the same "verify before asking" discipline as
  `refinement-verify-vault-before-trusting-tickets-no-credentials-claim.md` (check the vault yourself,
  don't just relay the ticket's own unverified claim) — here applied to confirming an Ads account's
  non-existence rather than a hosting credential's existence.
