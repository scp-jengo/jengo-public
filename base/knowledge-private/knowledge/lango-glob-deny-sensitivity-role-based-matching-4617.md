---
title: Lango glob "*" stops at "/" - fail-open for Deny and sensitivity, role-based matching fix (task 4617)
source: JengoWork task 4617 (Lango, board 64)
type: project
date_integrated: 2026-09-30
tags: [lango, glob, policy, fail-open, adr-0007]
relevance_to_jengo: general rule - "narrower match = safe" only holds for permissive rules
---

# Narrow matching is safe for Allow, unsafe for Deny and sensitivity

- Finding: a glob matcher where a single `*` stays segment-scoped (stops at `/`) is applied to raw shell/SQL text. A deny
  pattern for a recursive delete then misses the same command on an absolute path, and a high-sensitivity entry misses the
  command, so the sensitivity gates are skipped.
- ADR 0007's "narrower means deny, not leak" is only true for Allow. Deny rules and sensitivity ratings fail OPEN when narrow.
- Obvious fix (separator-less `*` per protocol) is itself a leak: it widens Allow (`cat /var/log/*` would match `../../etc/shadow`).
- Chosen default (non-blocking decision proposal C): choose matching mode by ROLE, not protocol. Broad for
  Deny/RequireApproval/RequireStepUp and endpoint sensitivity patterns on Ssh/Database targets (`Target.Kind`); narrow for
  Allow, leases, Resources. Fails safe both ways. HTTP unchanged.
- Sibling 4628 edits the same `Match` loop (backtracking); merge order matters.
- Generalisation: for any matcher, ask per rule type which direction of error is the dangerous one.
- Related: [[lango-glob-single-star-backtracking-never-retries-double-star-4628]],
  [[lango-webauthn-enrolment-4619-bearer-only-none-attestation-cannot-prove-possession]].
