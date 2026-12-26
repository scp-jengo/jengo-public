---
title: Refinement — find the codebase's own existing role-gate class before drafting a new access-control spec
source: backlog refinement of a role-restricted registry view
type: pattern
date_integrated: 2026-08-09
tags: [clickup-refinement, access-control, role-gating, spec-writing]
relevance_to_jengo: sharpens Definition-of-Ready drafting for any "role X should only see Y" backlog item — grep for an existing analogous filter class first, it supplies the correct scope, the testable acceptance bar, and the Technical-notes pointer in one search
---

# Refinement: reuse the codebase's own existing role-gate class as the spec anchor

## Core Claim

When a backlog ask is "role X should only see subset Y of some entity," the fastest and most
accurate way to draft the Definition of Ready is not to design the access-control mechanism from
scratch — grep the codebase for whether it already has a reusable role-gating helper for a
*different* sensitive field on the same entity/controller. If one exists, it tells you three things
at once: (1) the correct enforcement layer (server-side, not UI-only), (2) which sibling endpoints
need the same treatment (list + search + detail, not just the list the ticket names), and (3) the
exact file/line to cite in Technical notes so the implementer copies a working pattern instead of
inventing one.

## Concrete Instance

A backlog item asked that users with the plain user role only see items of the highest verification grades in a registry view. Investigation found:

- The grade field is a curator-set A-F grade; A/B mean confirmed-correct, C-F (and null) mean unreviewed or flagged.
- The list, search and by-id endpoints were all anonymous-by-default, and the grade was only an optional filter the CALLER chooses; nothing enforced a restriction based on the caller's role.
- The codebase already had the reusable pattern needed: a small security class that gates a different sensitive field (a static `CanView(user)` check applied server-side at serialization time, with a frontend mirror).
- This shape (anonymous-by-default controller plus an established role-gate class that was not extended to a new sensitive field) had surfaced before, but this time it was caught during **refinement** (writing the spec) rather than **review** (checking a diff). Catching it here is strictly cheaper: the Done-when list can name every endpoint and the exact reuse target before any code is written.

## Mechanism / How to Repeat This

1. Read the field the ticket names (grep the entity, migration, and the frontend page that displays
   it) to get its concrete value domain (here: A-F grades, not a free string).
2. Grep the controller for existing `[Authorize(Roles = ...)]` vs `[AllowAnonymous]` on the
   endpoints that expose that field — this tells you the current (usually wider-than-intended)
   blast radius: list, search, AND direct-by-id are commonly all anonymous even when only the list
   page is named in the ticket.
2b. Deep-link check: if GetById is also anonymous, the Done-when list must include it explicitly —
   otherwise a determined User-role account can bypass the list filter by guessing/copying a detail
   URL, defeating the ticket's own intent.
3. Grep `Security/` (or equivalent) for an existing `*VisibilityFilter`/`*RedactionFilter`/similar
   class gating a DIFFERENT sensitive field on the SAME entity. If found, that class's shape (a
   static `CanView(user)` + an `Apply(value, user)` used at serialization time, not client-side) is
   the enforcement pattern to specify — cite its file:line directly in Technical notes.
4. Write Done-when as one checkbox per endpoint the field is exposed through (not just the one the
   ticket's prose named), plus one checkbox confirming unaffected roles are unaffected.

## Connections to Existing Knowledge

- Same underlying shape as an earlier review finding where a new chat tool skipped the existing role-gate class. That case caught the gap in a NEW PR's diff at review time; this case is the same class of gap found in EXISTING controller code during refinement, before any PR exists. Worth a standing audit habit: for every field with curator-only or role-sensitive semantics, confirm it has an explicit role-gate, not just an optional query filter.

## Actionable Takeaway

Before drafting Done-when/Technical notes for any "role X should only see subset Y" refinement
ticket: grep for an existing role-gate class on the same entity FIRST. It is faster than designing
the mechanism from the ticket's prose alone, and it structurally prevents the common miss of
covering only the list endpoint while leaving search/detail-by-id open to the same caller.
