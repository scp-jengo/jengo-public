---
title: Bridging a header-chain grouping key to a stale fallback key must match on subject alone, not subject+domain
source: JengoWork task 1456 (board 37, JengoMail — "Conversatieweergave (threading)"), PR #20, review round 2 fix
type: pattern
date_integrated: 2026-09-14
tags: [review-checklist, grouping-key, backfill-migration, incremental-sync, jengomail, threading, fallback-heuristic]
relevance_to_jengo: Direct follow-on to review-grouping-key-redesign-no-reconciliation-for-preexisting-rows-1456.md
  (round 1's finding: a header-chain key never equals a fallback key by construction, so
  pre-existing rows never rejoin). This doc is what happened when actually WRITING that
  reconciliation: the natural-looking fix (match on the SAME fallback key the old row already
  has) fails its own regression test immediately, for a structural reason easy to miss until a
  real two-participant test case is run.
---

# Review check: a subject+domain reconciliation bridge misses the two-participant case a subject-only bridge catches

## Core Claims

1. When bridging a NEW header-chain-resolved grouping key ("ref:...") to an OLD row still on
   a subject+domain fallback key ("subj:<subject>|<domain>"), the obvious-looking approach —
   recompute the fallback key from the NEW message's own subject+domain and look for an
   existing row with that exact key — silently fails for any conversation where the two
   messages come from DIFFERENT senders (i.e. almost every real back-and-forth conversation).
2. Mechanism: `FallbackThreadKey(subject, fromAddress)` embeds the CURRENT message's OWN
   sender domain. A root message from `[email removed]` and a reply from
   `[email removed]` produce `subj:aanbieding|customer.com` and
   `subj:aanbieding|mijnbedrijf.com` respectively — different keys, even though they are
   trivially the same conversation and the reply's own real References header proves it.
3. The domain component of the fallback key was only ever a reasonable disambiguator for the
   STANDALONE case (a single message computing its own key when it has no Message-ID at all)
   — it was never designed to bridge two DIFFERENT messages' independently-computed fallback
   keys against each other. Reusing it unmodified for reconciliation carries that unstated
   assumption (same sender) into a context (bridging a REPLY to its ROOT) where the assumption
   is usually false.
4. This is easy to miss in code review or even in a hastily-written test, because a test that
   picks the SAME sender address for both the "old" and "new" message in a reconciliation test
   passes trivially — the bug only shows up when the test deliberately uses two different
   senders, which is what a real inbox conversation actually looks like.

## Architecture / Mechanism (concrete instance: JengoMail MailSyncService)

```
Old row (frozen by ThreadKeyBackfillV2):
  Subject: "Aanbieding", From: [email removed]
  ThreadKey = "subj:aanbieding|customer.com"

New reply (real References header, own sender is the account owner replying):
  Subject: "Re: Aanbieding", From: [email removed]
  Real key = "ref:<root-message-id>"

Reconciliation attempt v1 (WRONG — matches on full fallback key):
  bridgeKey = FallbackThreadKey("Re: Aanbieding", "[email removed]")
            = "subj:aanbieding|mijnbedrijf.com"      // != old row's "subj:aanbieding|customer.com"
  => lookup finds nothing, old row never migrates, exact same bug as round 1

Reconciliation attempt v2 (CORRECT — matches on normalized subject only):
  bridgeKeyPrefix = "subj:" + NormalizeThreadKey("Re: Aanbieding") + "|"
                  = "subj:aanbieding|"
  => matches ANY row (regardless of domain) whose ThreadKey starts with that prefix
  => old row migrates onto "ref:<root-message-id>", conversation reunites
```

Implemented as `MailSyncService.ReconcileStaleFallbackThreadKeyAsync`: whenever a message's
computed key is header-chain-based (`"ref:"` prefix), it looks up existing rows in the same
account+folder whose `ThreadKey` starts with `"subj:" + NormalizeThreadKey(subject) + "|"` (a
SQL `LIKE` prefix match, not an equality match) and migrates them onto the new key.

## Verification method used

Wrote the reconciliation matching on the full fallback key first (domain included) — the
obvious-looking fix, directly generalizing round 1's diagnosis. A regression test seeding a
root row from one address and a reply item from a DIFFERENT address (deliberately modeling a
real two-way exchange, not two messages from the same sender) failed immediately: `Total == 2`
instead of the expected `1`. Narrowing the match to normalized-subject-only fixed it. A second
test (unrelated subject, different sender) confirms the loosened match doesn't over-merge
unrelated stale conversations that happen to share nothing but folder/account scope.

## Implications for Jengo

- Whenever writing (not just reviewing) a bridge/reconciliation step between two independently
  computed heuristic keys, explicitly enumerate which INPUT FIELDS the two sides of the bridge
  are allowed to differ on before coding the match condition. For a "same conversation, two
  different participants" bridge, the sender/domain of either side is exactly the kind of field
  that SHOULD be allowed to differ — matching on it defeats the bridge's own purpose.
- A reconciliation regression test that reuses the same sender address for both the "old" and
  "new" side is not a real regression test for this bug class — it cannot distinguish a correct
  subject-only bridge from a broken subject+domain bridge. Always model the two-participant case
  explicitly (different senders) when testing a conversation-merge/reconciliation fix.
- This is a general trap, not JengoMail-specific: any "look up an existing record by
  recomputing today's heuristic key from today's data" reconciliation is at risk if the
  heuristic key embeds a field that legitimately varies across the two records being bridged
  (sender, timestamp, one-sided status flag, etc.) — prefer matching on the subset of the key
  that is genuinely invariant across the bridge (here: normalized subject), not the full key.

## Connections to Existing Knowledge

- Direct sequel to `review-grouping-key-redesign-no-reconciliation-for-preexisting-rows-1456.md`
  (round 1's finding on this same task/PR: header-chain keys and fallback keys never collide by
  construction, so pre-existing rows never rejoin without an explicit reconciliation step). That
  doc identifies the GAP; this doc is what happened writing the FIX for the gap — the naive fix
  has its own narrower gap, found only by testing the realistic two-participant case.

## Actionable Takeaways

- Add to the same named review check as round 1 ("grouping-key redesign + pre-existing rows"):
  when a reconciliation bridge is present, additionally check whether its match condition
  embeds a field (sender/domain, timestamp, participant-specific flag) that legitimately
  differs between the two records being bridged — if so, the bridge likely needs to match on a
  narrower, genuinely-invariant subset of the key instead of the full key.
- On JengoMail specifically: PR #20 (task 1456) round 2 — `ReconcileStaleFallbackThreadKeyAsync`
  in `MailSyncService.cs` matches on normalized-subject prefix only, verified via
  `IncrementalSync_ReplyToPreExistingFallbackKeyedThread_MergesIntoSameThread` (different
  senders on each side) and `IncrementalSync_UnrelatedSubject_DoesNotMergeIntoExistingFallbackThread`
  (guards against over-merging).
