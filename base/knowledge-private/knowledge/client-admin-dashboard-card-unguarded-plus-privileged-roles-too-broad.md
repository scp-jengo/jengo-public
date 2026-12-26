# a client Insights — Admin Dashboard card renders unconditionally + PRIVILEGED_ROLES too broad for an Admin-only backend endpoint

**Task:** 869eg5kc7 (refined 2026-08-10), split off as 869eg5te8.

## The pattern

An Admin-only backend feature can leak to non-Admin users through **two independent frontend
gaps stacked on top of each other**, not just one:

1. **Route-level gate uses the wrong role set.** An admin-only route can be wrapped in a
   `RequireRole` check that uses the broad "sees the full sidebar" role set instead of
   "Admin only." The backend controller is correctly Admin-only, so route guard and backend
   enforcement disagree (the backend still protects the data).
2. **The dashboard tile that links to it has NO gate at all.** `AdminDashboard.jsx`'s card list
   (Categories, Users, API Keys, Prompts, Settings, …) renders unconditionally for anyone who
   can reach `/admin` at all (i.e. anyone in `PRIVILEGED_ROLES`) — individual cards are never
   filtered by the target route's actual required role. So even pages that DO have the correct
   `allowed={[ROLES.ADMIN]}` guard (Settings, Plans, Subscribers) still show their card to
   Manager/Proposer/Agent; clicking just redirects them back to `/` — a dead click, not a leak,
   but still wrong UX. Where layer #1 above also applies, the click does NOT redirect
   — the page opens for non-Admin privileged roles (the backend still refuses the data).

## Why this matters for future refinement/audit passes on this repo

`PRIVILEGED_ROLES` is a legitimate, intentionally-broad constant for "show the full sidebar
nav" (see `App.jsx` comment: "every other item is restricted to PRIVILEGED_ROLES, hidden from
[a plain User] role"). It is NOT a proxy for "Admin-equivalent." Any ticket alleging "X admin
page shouldn't be visible to a regular user" on this repo should check BOTH:
- Does the route's `RequireRole allowed={...}` match the backend controller's actual
  `[Authorize(Roles=...)]`? (compare literally, don't assume PRIVILEGED_ROLES ≈ Admin)
- Does the AdminDashboard (or any other index/menu page) render a card/link to that route
  without checking the same role set the route itself requires?

Grep `App.jsx` for every `RequireRole allowed={[ROLES.ADMIN]}` occurrence (Users, Settings,
Plans, Report Purchases, Subscribers) — these are the established "true Admin-only" precedent
to match, vs. the far more common `allowed={PRIVILEGED_ROLES}` used for genuinely
shared-privileged features (Categories, Types, Languages, WordPress config, etc., which ARE
meant for Manager/Proposer/Agent too).

## Distinct from prior RBAC findings on this repo

Pitfall #58 (`a client-insights-asymmetric-rbac-write-only.md`) is about WRITE-gated backend
with an ungated READ/frontend side — a missing gate entirely. This is different: a gate DOES
exist on both sides, but the two gates use different role sets, plus a THIRD ungated surface
(the dashboard tile) sits in front of even the correctly-gated pages. Three-gate pattern
(backend role check, frontend route role check, frontend menu/nav visibility) needs each layer
checked independently — a correct middle layer doesn't guarantee the outer layer is filtered
too.

## Reuse

When speccing a role-visibility fix on this repo, always name BOTH edits explicitly in
Technical notes (route guard AND the linking card/nav item) — fixing only the route leaves a
dead-but-visible tile for non-Admin roles, which is a smaller but real polish gap worth listing
in Done-when even if it's not the security-relevant half.
