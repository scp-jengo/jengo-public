---
title: Asymmetric privilege-transfer guard — promotion checked, demotion-from-top not
source: task 869cpkj75 (User Roles & Permissions review)
type: pattern
date_integrated: 2026-08-25
tags: [code-review, authorization, rbac, correctness, live-verification]
relevance_to_jengo: Jengo runs review sessions across every project board. This is a
  reusable bug shape in any codebase that adds role-based access control with an
  "at most one top-role holder" invariant (Owner-per-tenant, Admin-per-org, etc.) — the
  kind of feature that recurs constantly across the projects Jengo reviews.
---

# Asymmetric privilege-transfer guard

## Core Claims

1. A role-change endpoint for a singleton top-role (Owner, Super Admin, etc.) is
   commonly guarded in only one direction: "only the current top-role holder may
   promote someone else into the top role." This correctly prevents a second
   top-role holder from being created.
2. The same guard says nothing about the opposite direction: a caller with the
   generic "manage members" permission (e.g. Admin) directly demoting the CURRENT
   top-role holder to a lower role. Since the guard's condition checks
   `newRole == TopRole`, it is false for a demotion, and the write proceeds
   unconditionally.
3. Result: any Admin can silently strip the Owner's role, leaving the resource
   with zero top-role holders — no crash, no race, just one clean unconditional
   write, directly violating a "never leave zero top-role holders" invariant the
   code's own comment often states as the design goal for the *other* direction.
4. This is easy to miss on review because the PR's own tests correctly cover the
   guarded promotion direction and the correct atomic-transfer direction, but
   never test the third case: a non-top-role caller changing the CURRENT
   top-role holder's own row to a non-top role.
5. It is usually reachable straight from the shipped UI too — a role `<select>`
   dropdown rendered for every member row (including the top-role holder's own
   row) whenever the viewer has the generic manage-members permission, with no
   extra guard disabling that one row.

## Key Concepts

- **Singleton top-role invariant**: a business rule that a resource (site,
  tenant, org, project) has *at most one* holder of its highest role at a time.
- **Directional guard**: an authorization check written to stop one specific
  state transition (A→B) that a developer was thinking about, while leaving the
  mirror transition (B→A, or B→C) completely unguarded because it wasn't the
  transition the developer was picturing when they wrote the `if`.

## Architecture / Mechanism

The vulnerable shape, in a team-members role-update endpoint:

```csharp
if (newRole == SiteRole.Owner && callerRole != SiteRole.Owner)
    return Results.Forbid();   // guards: Admin promotes someone to Owner

// ... no guard here for: target.Role == Owner && newRole != Owner ...

target.Role = newRole;         // an Admin PATCHing the Owner's own row to
                                // "Admin" reaches here unguarded
```

The fix is to guard the OTHER direction too: changing a row that currently holds
the top role, to anything other than the top role, must either require the caller
to BE that row's user, or must only ever happen as the automatic demotion half of
an atomic "promote someone else to top role" transaction — never as a
free-standing PATCH initiated by a third party.

## Implications for Jengo

- Added as a new numbered check ("ASYMMETRIC-PRIVILEGE-TRANSFER-GUARD CHECK,
  fifty-eighth branch") in `AgentCoordinator.cs`'s `BuildReviewTaskPrompt`, in the
  same style/place as the ~57 other accumulated review-pattern checks that prompt
  already carries. Future review sessions across ANY project board will now be
  explicitly prompted to check both directions of a role-change guard before
  approving.
- The bug was found not by reading code alone, but by writing a throwaway xUnit
  test reproducing the exact live sequence (seed Owner + Admin, Admin PATCHes
  Owner's row, assert response + re-read the member list), per this same
  protocol's existing "verify live, don't just read code" discipline. Static
  reading alone made the gap plausible but not certain until the test ran green
  (200 OK, 0 remaining Owners).

## Connections to Existing Knowledge

- Same family as the other "CHECK BEFORE FORMING VERDICT" patterns embedded in
  `AgentCoordinator.cs`'s review prompt (SCOPE CHECK, GATE-CONFIGURATION-WRITE-
  PATH-UNPROTECTED, CHILD-ID-NOT-SCOPED-TO-PARENT, etc.) — all catch a
  correctness/authorization gap that compiles clean and passes the PR's own
  test suite, only surfacing under a live-reproduction test the review session
  writes itself.
- Distinct from CHILD-ID-NOT-SCOPED-TO-PARENT (IDOR via missing parent-scoping)
  and GATE-CONFIGURATION-WRITE-PATH-UNPROTECTED (a config write path bypassing a
  gate entirely) — this one is specifically about a guard that exists, is
  correctly written for the transition its author was thinking about, and is
  simply silent on the mirror transition.

## Actionable Takeaways

- When reviewing any role-change/ownership-transfer endpoint with a singleton
  top-role invariant, explicitly test the "lower-privileged caller demotes the
  CURRENT top-role holder directly" case — not just "can a lower role promote
  itself/someone else to the top role."
- Prefer a design where the top-role holder's own row can ONLY be mutated by
  the atomic transfer flow (never a general-purpose "any Admin can PATCH any
  member's role" endpoint), removing the asymmetry structurally rather than
  patching the guard.
