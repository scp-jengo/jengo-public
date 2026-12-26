---
title: Composite audit sink partial failure — compensate, don't roll back
source: Lango task 3141, PR <github-org>/lango#12
type: pattern
date_integrated: 2026-09-16
tags: [audit-log, append-only, hash-chain, transactionality, lango]
relevance_to_jengo: reusable design pattern for any Jengo-owned system with an append-only,
  hash-chained or otherwise immutable audit/event log fanned out to multiple sinks (Lango
  enforcement, JengoWork event streams, any future WORM-style break-glass log)
---

# Composite audit sink partial failure — compensate, don't roll back

## Core Claims

1. When a single logical write fans out to several append-only sinks and one sink fails partway
   through, the sinks that already succeeded cannot be "rolled back" — an append-only store has no
   delete/edit primitive, and adding one to fix this would defeat the reason it is append-only
   (tamper-evidence).
2. Leaving the succeeded sinks untouched is not neutral: a bare, well-formed, correctly-chained
   record for an action that was ultimately denied is indistinguishable from a genuine record of a
   completed action, and a hash chain actively vouches for that false reading.
3. The fix is to compensate, not roll back: append ONE MORE record to every sink that already holds
   the write, explicitly marked as voiding it. This works within the append-only constraint instead
   of fighting it.
4. The compensating record must identify what it voids by content (e.g. hash + sequence of the
   voided record), never by its position in the chain (e.g. "the record immediately before this
   one") — concurrent writers can interleave a genuine unrelated record between the original write
   and the compensation at the same sink, breaking any positional assumption.
5. Two-phase write (stage across all sinks, commit or abort together) is the theoretically cleaner
   alternative, but for a store whose real durability mechanism already does most of the same work
   (fsync-to-disk per record, hash-chained-to-tail per record) it means building and maintaining a
   second, shadow write path just to support an abort case — often not worth it unless a sink's
   write is expensive enough that even a compensated record is a real cost, not just a marked one.

## Key Concepts

- **Compensating record**: a normal append, not a special write mode — same interface, same
  durability guarantees, distinguished only by its own content (an explanation prefix, a decision
  field repurposed to the "this didn't happen" value).
- **Content-addressed voiding**: identify the voided record by a value that travels with it (hash,
  sequence number) rather than by structural position, so the reference survives concurrent
  interleaving at the same sink.
- **All-or-nothing over configured sinks, not just over the guarded action**: the original bug was
  applying the "any sink failing denies the action" rule only at the action layer while leaving the
  sink layer partially, silently inconsistent with that denial.

## Architecture / Mechanism

`CompositeAuditSink.AppendAsync` (Lango, `src/Lango.Enforcement/InMemoryAuditSink.cs`):
1. Iterate sinks in order; on the first failure, stop (later sinks were never going to be called
   anyway under the existing all-or-nothing rule — no change needed there).
2. For every sink that succeeded before the failure, append a compensating record: same actor/
   target/action context as the original, `Decision` flipped to the "denied" value, `Explanation`
   prefixed with a stable machine-greppable marker and naming the voided record's hash + sequence.
3. Still throw from the composite either way — the action stays denied regardless of whether
   compensation itself fully succeeded. If compensation ALSO fails on a sink, report that as a
   distinct, more severe condition (don't silently swallow it) — this is the one case the pattern
   cannot fully close, and pretending otherwise would be worse than saying so.
4. The chain verifier needs zero changes: a compensating record is just the next record, correctly
   linked. This is a major reason to prefer this pattern — it doesn't touch the trust mechanism
   (`AuditChain.Verify`) at all, it just adds a new record shape for that mechanism to see.

## Implications for Jengo

- Any Jengo-owned append-only/event-sourced log fanned out to multiple sinks (an audit trail, a
  compliance log, the JengoWork `events/*.jsonl` streams if they ever gain multi-destination fan-out)
  should default to this pattern over inventing a rollback mechanism for something inherently
  append-only.
- The "identify by content, not position" rule generalizes beyond audit logs: any compensating/
  corrective write into a concurrently-written append-only stream needs the same discipline.
- Composability check worth repeating elsewhere: does the compensation mechanism still work against
  a sink that refuses deletion/rewriting by design (e.g. Lango's planned break-glass appender-only
  sink, ADR 0022)? Here, yes — compensation never asks for delete/rewrite, only append. That is the
  test to run before applying this pattern in a new context: confirm the "undo" path is itself just
  another append.

## Connections to Existing Knowledge

- Lango ADR 0016 (`docs/adr/0016-an-audit-write-failure-fails-the-action.md`) already named this
  exact gap in its own Consequences section and is the reason the fix exists; the new ADR 0031
  supersedes that specific paragraph's open question without editing the original record (per this
  repo's own ADR convention: never edit a record to change a decision).
- Related to [[jengoagi-orchestrator-requeues-already-shipped-tasks]] and other append-only-log
  patterns in the Jengo event-stream design (`jengo-knowledge-private/events/SCHEMA.md`) — same
  "never rewrite existing lines" invariant, same class of problem if that stream is ever fanned out
  to multiple destinations.
