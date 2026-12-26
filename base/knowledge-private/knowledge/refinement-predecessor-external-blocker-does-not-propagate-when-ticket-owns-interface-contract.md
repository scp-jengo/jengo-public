---
title: A predecessor's external-credential blocker doesn't automatically propagate to a downstream ticket that only consumes an interface contract, not the blocked capability itself
source: JengoWork task 378 refinement (coachingplatform)
type: pattern
date_integrated: 2026-08-16
tags: [jengowork, clickup-refinement, hard-predecessors, needs-input, coachingplatform]
relevance_to_jengo: Sharpens the existing "predecessor chain alone is not a needs-input trigger" rule for the specific case where the predecessor is itself blocked on a missing external credential.
---

# A sibling ticket's external-credential blocker doesn't automatically inherit downstream

## Core Claim

JengoWork task 378 ("Auto-grant access after mock payment completion", coachingplatform board 8)
depends on two upstream tickets: 377 (`Pakket` CRUD — the package entity doesn't exist yet, status
`refined`) and 385 (Stripe checkout URL scaffold — status `needs input`, blocked on a missing
Stripe API key per `jengowork-coaching-platform-board8-coachingplatform-repo-mapping.md` claim 9).

385 is the ticket that will eventually build the real Stripe redirect that lands on 378's
success-handling endpoint. It would be easy to conclude 378 inherits 385's blocker transitively —
"can't build the payment-success handler until the thing that redirects to it exists." That
conclusion is wrong here, and the distinguishing question is: **does this ticket need the
predecessor's *output*, or does it need the predecessor's *blocked capability*?**

- Task 378 needs *a* success-URL with a package id in it. It does **not** need a real Stripe
  checkout session, a real Stripe API key, or any live call to Stripe at all — the ticket's own
  description explicitly scopes it as "trust the success URL param, no webhook verification
  needed yet."
- Because 378's own scope can define the success-URL contract itself (e.g. `?pakketId={id}`,
  deelnemer identity read from the existing authenticated session rather than the URL), it can be
  built and tested with a manually-constructed URL today — no dependency on 385 actually landing,
  let alone on 385's Stripe key existing.
- 377, by contrast, is a genuine hard predecessor: the `Pakket` entity 378 grants access *to*
  literally does not exist on `main` yet. There is no way to define around that — 378 cannot be
  implemented at all until 377 merges.

Result: 378 refined normally with 377 named as `HARD PREDECESSOR` (first Done-when checkbox), 385
named only in Technical notes as "will build the real redirect later, not required for this
ticket's own scope" — not moved to `needs input`.

## The General Pattern

When ticket B's Done-when references ticket A's output:
1. Does B need A's *data model/entity* to exist (a genuine structural predecessor)? → HARD
   PREDECESSOR, still `refined`, per the existing rule in `clickup-refinement.md`.
2. Does B need A's *external credential/capability* (the thing A is itself blocked on) to be
   directly exercised by B's own acceptance criteria? → only then does A's `needs input` blocker
   propagate to B.
3. Does B only need an *interface shape* A will eventually produce, and B can define/own that
   shape itself, testing with a synthetic stand-in? → not a blocker at all. Write the contract
   into B's own Technical notes so A's eventual implementation has something to conform to.

Case 2 and case 3 look identical at first glance ("B depends on A") — the test is whether B's own
Done-when/How-to-test can be satisfied without ever touching the thing A is blocked on.

## Connections

- `jengowork-coaching-platform-board8-coachingplatform-repo-mapping.md` — claim 6 (the 377-385
  cluster) and claim 9 (385's own Stripe-key blocker) this task built on.
- `todo-task-own-dod-requires-pre-implementation-human-goahead.md` — sibling rule for the
  the owner-judgment-call flavor of `needs input`; this doc covers the predecessor-chain flavor
  instead, per the "A PREDECESSOR CHAIN ALONE IS NOT ONE OF THESE OPEN DECISIONS" guidance in
  `clickup-refinement.md`.
