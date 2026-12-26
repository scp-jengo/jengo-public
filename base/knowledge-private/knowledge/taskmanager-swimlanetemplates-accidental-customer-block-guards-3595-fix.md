---
title: A protection that holds only by accident (an omitted parameter) is a landmine for the next change
source: JengoWork task 3595, PR #118 review (<github-org>/taskmanager)
type: discovery
date_integrated: 2026-09-17
tags: [taskmanager, security-review, parallel-implementation-path, multi-tenant, fragile-protection]
relevance_to_jengo: codifies a review pattern for access checks that look broken but accidentally guard a second write path
---

# Accidental correctness: a second write path was only closed by a parameter omission

## Core Claims

1. A fix (task 3595) stripped two sensitive automation fields for tenant customers on the
   normal board-lane write endpoints. A review then looked for a second, parallel endpoint
   that writes the same two fields from stored template data.
2. That parallel endpoint had no explicit customer check in its write logic. It was safe for
   an unrelated reason: its access helper was called without the tenant-aware optional
   parameters, so for a tenant customer the access lookup always came back empty and the
   whole endpoint answered 404. The sibling endpoint one file over threads those parameters
   through correctly, so the omission is almost certainly an oversight, not a design decision.
3. Verified with a throwaway integration test (written, run, then discarded, never
   committed): a customer with full access on their own board got a 404 from the first gate
   line, before any later check could run.

## Key Concepts

- **Parallel implementation path ungated**: a review-checklist pattern for a second endpoint
  that writes the same sensitive field(s) without the newer endpoint's gate. This instance was
  checked and found not reachable, but only because of an unrelated, fragile mechanism.
- **Accidental correctness**: the system is safe today for the wrong reason (a parameter
  omission, not an explicit "customers may not do this" guard). Treat it as a landmine for the
  next change, not a settled fix.

## Implications for Jengo

- If a future task makes such an endpoint reachable for customers (a reasonable self-serve
  feature ask), the natural minimal fix is to pass the missing parameters through, matching
  the sibling endpoint. Doing only that would silently reopen the original problem: the write
  logic itself has no customer guard. The same PR must add the explicit guard at the write
  sites.
- Before "fixing" an endpoint that looks wrongly unreachable for some role, ask what else its
  unreachability is protecting.
- Not every suspicious-looking parallel write path is reachable: verifying with a real
  throwaway test beats stopping at "structurally looks bad".

## Actionable Takeaways

- Replace accidental protection with an explicit guard when you touch the area.
- Flag it explicitly in review when a PR widens access to such an endpoint without adding the
  guard.
