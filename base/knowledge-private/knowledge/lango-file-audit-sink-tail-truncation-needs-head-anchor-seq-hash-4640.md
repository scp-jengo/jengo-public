# Lango FileAuditSink: a hash chain cannot detect tail truncation, and verify-on-open is not the fix (task 4640)

## Core Claims
- A hash-chained append-only file always has a valid prefix: drop the last N complete lines and what is left still verifies with `AuditChain.Verify`, and the sink resumes with consecutive sequence numbers. Deleting the file restarts at genesis. Nothing inside the file can show the loss.
- A plain, unkeyed chain hash lets anyone who can rewrite the file edit a record and recompute every later hash, and the result verifies. So the gap is wider than a scan's "truncation" wording: it is truncation, deletion AND full rewrite.
- Verify-on-open (a sink that only parses the last complete line on open verifies nothing) is necessary but not sufficient. It only catches a careless edit that leaves stale hashes. Only a comparison of (sequence, hash) against something outside the writer's reach catches truncation and rewrite: the anchored head must be present in the file at that sequence with that exact hash.
- Anchor BEHIND the log is normal (crash between append and anchor publish) and must catch up, not alarm. Anchor AHEAD of the log, or a different hash at the same sequence, is the violation.
- A local sidecar anchor is only as strong as the separation between log and anchor. A host admin (the same person who can clear append-only attributes or change the protecting ACL) rewrites both. Only an off-host store with read-back closes the finding for that attacker. State that limit in the ADR and the task instead of letting a local anchor read as "fixed".

## Policy split that the ADRs already imply
- Ordinary `FileAuditSink`: violation throws (ADR 0016, an audit failure fails the action).
- `BreakGlassAuditSink`: `BreakGlassService.DeclareAsync` catches `AuditWriteException` and still grants access (ADR 0032). If the sink simply threw on a violation, every future break-glass episode would go unrecorded silently, which is worse than the violation. So it must append an in-band `audit.integrity-violation` record, log critical, and keep accepting records.
- `AuditWriteException` is `sealed`, so a violation needs a sibling exception type.

## Implications for Jengo
- When a scan or task says "anchor the head externally", ask where the anchor lives relative to the attacker before scoping. A same-host anchor is a partial fix; say so and keep the off-host store as an explicit follow-up behind the same interface.
- The DB-backed `AuditStore` chain has the same class of gap; it was left out of task 4640's scope on purpose.

## Process notes
- Board 64 description cap is 2485 chars; a full six-section spec drafted at ~2900 needed four trim passes. Budget the sections before writing (Problem/Solution ~350 each, Done-when ~900, rest ~700).
- A non-blocking decision proposal (options A/B/C, stated default, "no reply = C") lets the task go to `refined` instead of `needs input` when the first slice does not depend on the answer.

## Connections to Existing Knowledge
- `lango-adr-numbering-collision-on-develop-merge-3150.md` (next free ADR here is 0036; 0033 is duplicated)
- `lango-board64-preauthored-adr-descriptions-exceed-charcap.md`
- `lango-openshell-runtime-adapter-4445-phase0-design.md`

## Actionable Takeaways
- Implementation lives in task 4640 (Lango board 64, status `refined`, value 13 / effort 8 / risk 35 / intent_confidence 65).
- Tests to expect: drop last k lines, delete file, edit middle record, anchor-behind, break-glass-continues.
