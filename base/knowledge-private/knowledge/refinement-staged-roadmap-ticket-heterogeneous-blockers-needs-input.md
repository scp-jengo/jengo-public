---
title: Staged roadmap ticket bundling features with heterogeneous technical blockers - split-scope needs the owner
source: task 869eftvd8 (Trip Planner / a client project), 2026-08-09
type: pattern
date_integrated: 2026-08-09
tags: [clickup-refinement, needs-input, staged-roadmap, predecessor-gating, mobile, wallet, nfc, ar]
relevance_to_jengo: refinement disposition logic for numbered "Stap N" / phased roadmap tickets that bundle multiple sub-features
---

# Staged roadmap ticket with heterogeneous blockers

## Core Claim

A single backlog ticket can bundle several distinct capabilities that look equally "blocked on the roadmap" from the title alone, but turn out to have completely different real dependencies once checked against the actual repo. Refining the whole ticket as one unit — either fully gated or fully open — is wrong in both directions when this happens.

## Case

Task 869eftvd8, "[Mobiel Stap 5] AR-kaart, Apple/Google Wallet tickets, NFC-check-in bij locaties," is step 5 of an explicit numbered roadmap (`Mobiel Stap 1` MVP audit -> `Stap 2` PWA -> `Stap 3` native iOS app -> `Stap 4` native Android app -> `Stap 5` this ticket). Steps 2-4 were all still `backlog`, unstarted.

The naive read: Stap 5 is built "on top of" Stap 3/4, so it's entirely blocked until those ship. A full repo search (`origin/develop`, zero `.xcodeproj`/`.gradle`/PWA manifest/Wallet/NFC code anywhere) confirmed no foundation exists for any of the four features named in the ticket (AR overlay, Apple Wallet, Google Wallet, NFC check-in, Watch display). But that's a foundation gap, not a dependency gap:

- **AR overlay via ARKit** genuinely requires a native iOS app to exist (Stap 3) — ARKit is not accessible from a web page. Hard blocked.
- **Apple/Google Wallet passes** are generated server-side (`.pkpass` file / Google Wallet API) and delivered via a plain web link from the existing booking flow. No native app or PWA needed at all.
- **NFC check-in** works via a physical NDEF tag programmed with a URL — tapping it makes the phone OS open that URL directly in the browser. No native app needed.
- **Apple Watch display** is not a separate deliverable: once a pass is added to iPhone Wallet, it syncs to a paired Apple Watch automatically. No watchOS development needed at all.

So of the four asks, one is hard-blocked on an unstarted sibling ticket and three are buildable today with zero roadmap dependency.

## Implication for Jengo

When refining a numbered/staged roadmap ticket ("Stap N", "Phase N", "Part N of M"):
1. Don't assume every named capability in a late-stage ticket shares the same blocker just because they're grouped under one step number.
2. Check each named capability's REAL technical dependency independently (does it need a native app shell? a specific OS API only reachable from inside an app? or can it be delivered as a plain web/backend feature?).
3. If the capabilities split into "buildable now" vs "hard blocked on an unstarted predecessor," this is a scope-priority decision, not a mechanical refinement fact. Write the full spec (so the analysis isn't lost), but move to `needs input` instead of `refined`/`todo`, and ask explicitly: split the buildable subset into its own ticket, or keep it bundled and wait for the predecessor?

## Connections to Existing Knowledge

- Same family as the "HARD PREDECESSORS" gating pattern already in `clickup-refinement.md` Phase 2.6 (pitfalls #13-15) — but those assume the WHOLE ticket shares one predecessor. This case is the fan-out variant: different sub-asks within one ticket have different predecessors (or none).
- Same family as `knowledge/todo-task-own-dod-requires-pre-implementation-human-goahead.md` (the pre-implementation human-goahead gate) — a scope-split decision is exactly the kind of judgment call that pattern says shouldn't be made unilaterally by a refining agent.

## Actionable Takeaway

For any bundled feature ticket: before drafting Done-when criteria, check each named sub-capability's technical foundation independently rather than inheriting one blocker for the whole ticket. A useful mobile-specific fact worth remembering on its own: Wallet passes (Apple/Google) and NFC check-in via NDEF URL tags need NO native app — only ARKit/ARCore-class camera APIs do, and Wallet-pass Watch sync is automatic once the pass exists on iPhone.
