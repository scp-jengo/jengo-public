---
name: lango-postgres-pep-functioncall-allowlist-4600-audit-gap-adr-premise
description: Lango task 4600 (database PEP wire handling of FunctionCall and unknown message types) - refinement found the Accepted ADR 0033 itself asserts the flawed "relay everything else byte-for-byte" premise, PEP-local refusals write no AuditRecord (so an "audited denial" criterion needs a new EnforcementPoint entry), and COPY-data "still works" is probably not true today
metadata:
  type: project
---

Task 4600 (Lango, JengoWork board 64, security-scan intake), refined 2026-09-30
to `refined` with value 13 / effort 5 / risk 40 / intent_confidence 85. The ticket was correct that a
function-call message and every unknown message type were relayed without a decision. Verifying its acceptance criteria against the code turned up three things it did not say.

## 1. The ADR holds the flawed premise, so the fix is an ADR amendment too

`docs/adr/0033-database-pep-terminates-postgresql-decides-per-statement.md` (there are TWO files
numbered 0033 on develop - pick the `database-pep` one) says every frontend message other than Q/P
"is relayed byte-for-byte ... deliberately ... the only way COPY and other sub-protocols keep working".
A ticket that says "switch to an allowlist" is contradicting an Accepted ADR's stated rationale;
put the ADR edit in the Done-when list, do not leave it as a silent code/ADR divergence.

## 2. PEP-local refusals are not audited - only `EnforcementPoint.EnforceAsync` writes AuditRecords

`DbSessionPep.DecideAsync` (and `SshSessionPep`) refuse an ambiguous batch WITHOUT consulting the PDP and
record only a `SessionStreamKind.Marker` in the session recording - no `AuditRecord`. The audit sink is
private to `EnforcementPoint`, reachable only via `EnforceAsync` -> `FinishAsync` (ADR 0016: an audit
write failure fails the action). So any "the refusal must be audited" criterion needs either
(a) a new small public audit-only refusal method on `EnforcementPoint` reusing `FinishAsync`/`DenyDecision`
with a new `DenialReason` and `observeOnly: false`, or (b) routing through `EnforceAsync` with a synthetic
action class, which then needs an allow-forwarding path. Trap on (a): `FinishAsync` converts any denial
into "Allowed, not enforced" when `Target.EnforcementMode == Observe`, so a protocol-level hard deny must
pass `observeOnly: false` or Observe mode would forward the very message being refused. Recommended (a):
FunctionCall carries an OID and args, no classifiable action, so a PDP route has nothing to match on.
Same gap exists for ambiguous-batch refusals (out of scope, but the new method would serve both).

## 3. Protocol facts that shape the design

- FunctionCall ('F') needs no Sync: libpq `PQfn` sends 'F' and waits for the response cycle ending in
  ReadyForQuery. Deciding it "at Sync" like a denied Parse would hang a lone 'F' forever. Refuse it
  immediately (ErrorResponse 42501 + ReadyForQuery), like a denied 'Q'.
- PostgreSQL itself FATALs (08P01) on an invalid frontend message type, so "unknown type -> FATAL 08P01
  and end the session" mirrors the backend. CopyData/CopyDone/CopyFail (d/c/f) are ignored by the backend
  outside COPY mode, so allowlisting them is policy-safe.
- libpq's large-object API (`lo_open`, `lo_read`, ...) uses the fast path, so a hard deny of 'F' refuses
  those clients; SQL-level `SELECT lo_*()` is a different gap (task 4607, classifier).
- Npgsql cannot emit 'F', so the regression test needs a raw TCP client using `PostgresWire` helpers, and
  `FakePostgresBackend` (tests/Lango.Enforcement.Tests/PostgresPepIntegrationTests.cs) silently ignores
  unknown types, so it needs a received-types log to prove "nothing reached the backend".

## 4. "X still works" criteria need a does-it-work-now check

The ticket's last criterion says COPY data "still works". By code reading it does not for COPY FROM
STDIN: d/c/f fall into the same `default:` branch, are buffered into the group, and are only forwarded
at a Sync - which the COPY sub-protocol never sends (COPY TO STDOUT is fine, that direction is a pure
relay). Not verified live (no COPY test exists); recorded in the ticket as "confirm in a test, file
separately, do not widen the PR". Pattern: before promising "unchanged behaviour" in a spec, find the
test that proves it today - if none exists, say the claim is unverified.

## Connections
- [[jengowork-lango-board64-preseeded-backlog-verify-trim-advance-3150]] - same pre-seeded-backlog handling
- [[lango-board64-preauthored-adr-descriptions-exceed-charcap]] - description was 3380 chars, cap 2485
- [[lango-sql-classifier-select-not-readonly-cte-dml-and-estring-splitter-4607]] - SQL-level sibling
- [[lango-select-into-classifier-3150]] - earlier fail-open in the same PEP

## Actionable takeaways
- On Lango refusal/audit tickets, check which component owns the audit sink before trusting an "audited" AC.
- On security tickets citing an ADR, grep the ADR for the behaviour being changed; add the ADR edit to Done-when.
