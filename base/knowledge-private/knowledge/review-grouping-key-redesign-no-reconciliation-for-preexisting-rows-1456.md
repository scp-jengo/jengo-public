---
title: Review check — a grouping-key redesign (threading/conversation-key) needs a reconciliation pass for pre-existing rows, not just a one-time backfill
source: JengoWork task 1456 (board 37, JengoMail — "Conversatieweergave (threading) + AI-threadsamenvatting"), PR #20, review round 1
type: pattern
date_integrated: 2026-09-11
tags: [review-checklist, grouping-key, backfill-migration, incremental-sync, jengomail, threading]
relevance_to_jengo: This is a new named review check in the same family as the many
  "review-*" checks already baked into the orchestration REVIEW-dispatch prompt (stale-hook,
  fail-open-default, sync-route-sets-but-never-clears, etc.) — same failure shape (a diff that
  is fully correct AND fully tested for brand-new data, but silently wrong for the majority
  real-world case of pre-existing data), different surface (a computed GROUPING key, not a
  gating flag or a hook priority).
---

# Review check: grouping-key redesign leaves pre-existing rows permanently unreconciled

## Core Claims

1. When a feature changes HOW records are grouped (a new/better computed key: a thread key
   from References/In-Reply-To headers, a canonical-id from a fuzzy-match algorithm, a
   dedup key from a new hash function), and ships a ONE-TIME startup backfill that
   recomputes the key for every EXISTING row at deploy time, check whether anything ALSO
   reconciles a pre-existing row's key against a BRAND-NEW row's key once the new row
   arrives via the ordinary incremental write path.
2. The common shape that misses this: the incremental sync/insert path computes a NEW
   row's key from data available on that row alone (its own headers, its own fields) and
   never looks up or updates any OTHER existing row. This is correct and sufficient for two
   brand-new records created after the deploy (they compute the same key independently,
   by construction). It silently fails for one brand-new record replying to/matching one
   PRE-EXISTING record, because the existing record's key was fixed by the one-time backfill
   and is never touched again.
3. This is not an edge case for any system with an existing, populated dataset (a live
   mailbox, an existing customer/lead table, an existing document library) — it is the
   COMMON case, since most real conversations/relationships predate the feature's deploy.
   Only brand-new-on-both-sides relationships (rare, freshly created after deploy) are
   correctly grouped by a design like this.
4. A test suite for this class of feature almost always seeds ALL rows of a test thread by
   hand with the SAME pre-computed key (to test the grouping SQL/UI), which structurally
   cannot catch this — it never exercises the backfill-then-incremental-sync interaction at
   all, because every seeded row already agrees on the key before the test starts.

## Architecture / Mechanism (concrete instance: JengoMail ThreadKey)

```
Pre-1456 row (root message, synced before this deploy):
  ThreadKey = "subj:<normalized subject>|<sender domain>"   (old, subject-only convention)

One-time startup backfill (Program.cs, gated by a Settings flag so it runs exactly once):
  ThreadKey = FallbackThreadKey(subject, fromAddress)        (unifies old format with the
                                                               new fallback format — fine)

New reply arrives via MailSyncService's ordinary incremental sync, AFTER the deploy:
  ThreadKey = ComputeThreadKey(ownMessageId, inReplyTo, references, subject, fromAddress)
            = "ref:" + normalize(inReplyTo)                  (references the ROOT's real
                                                               Message-ID header directly —
                                                               independent of anything cached
                                                               for the root row)

Root's row: "subj:aanbieding|customer.com"   (frozen since the one-time backfill)
Reply's row: "ref:[email removed]"   (computed fresh, never equal)
=> two separate 1-message "threads" instead of one 2-message thread.
```

`MailSyncService.UpsertEnvelopesAsync` only ever touches uids present in the CURRENT sync
batch (new/changed uids since the last `UidNext`) — it has no code path that revisits an
existing row's `ThreadKey` when a later message's own header chain resolves back to it.

## Verification method used

Static reasoning alone was enough to predict the mismatch (two different key prefixes,
"subj:" vs "ref:", can never collide), but it was confirmed live with a throwaway xUnit test
added to the existing test project: seed one root row with the backfilled fallback key,
insert one reply row with a key computed via the real `ComputeThreadKey` static method
(using realistic In-Reply-To/References values pointing at the root), call the real
`MailCacheService.TryGetThreadPageAsync`, and assert `Total == 1` — it returned `2`. The
throwaway test was deleted after confirming the failure; the full 35-test suite was
re-run afterward to confirm baseline was untouched.

## Implications for Jengo

- Whenever reviewing a diff that redesigns a GROUPING/DEDUP/CANONICALIZATION key and ships a
  backfill for existing rows, explicitly ask: "when a NEW row arrives that should join an
  OLD row's group, does anything update the OLD row (or look up its real identity), or does
  the new row just compute its own independent key and hope it matches?" If the old row is
  never revisited, this is a live gap for any live, previously-populated dataset.
- The fix generally requires a genuine reconciliation step, not a smarter one-time backfill:
  when a new row's key resolves via a real identifier (a header chain, a match against
  canonical data) to something an OLD row was never given the chance to independently
  derive, migrate the old row (and anything already grouped under its old key) onto the new
  key at write time.
- A test suite that hand-seeds every row of a "thread"/"group" fixture with an
  already-agreeing key is blind to this bug class by construction — for this class of
  feature, always also test the ACTUAL incremental-insert code path against a PRE-SEEDED,
  differently-keyed existing row, not just against a fresh empty table.

## Connections to Existing Knowledge

- Same family as `jengomail-threading-messageid-key-plus-partial-mock-verify-1456.md` (the
  implementer's own design note for this exact ticket) — that doc's "root-ref-or-own-identity"
  trick is correct for NEW rows in isolation; this doc is the gap in what happens when an OLD
  row (which predates the trick) needs to join a thread with a NEW row.
- Same failure shape as `sync-route-sets-but-never-clears` (a write path that's fully correct
  for the case its own author was thinking about, silently incomplete for a case involving
  pre-existing/external state) and `fail-open-default-on-existing-records` (a new field/key
  scheme that works going forward but never retroactively fixes what came before).

## Actionable Takeaways

- Add this as a named review check for any future threading/grouping/dedup/canonicalization
  PR, in any repo: "grouping-key redesign + pre-existing rows" — verify with a throwaway test
  seeding one OLD-format row plus one NEW row that should join it, not just fresh rows that
  already agree.
- On JengoMail specifically: PR #20 (task 1456) needs a genuine reconciliation step in
  `MailSyncService.UpsertEnvelopesAsync` (or a follow-up pass) before threading works for any
  existing conversation that gets a new reply — flagged CHANGES REQUESTED rather than merged.
