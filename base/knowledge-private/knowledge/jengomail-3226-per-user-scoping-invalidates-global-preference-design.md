---
title: JengoMail preference/UI-state design decisions must re-check origin/develop for per-user scoping (3215), not the local checkout
task: 3226 (JengoMail, "remember which mailboxes are open")
date: 2026-09-11
---

## Context
Refining a small feature ("remember which mailboxes are expanded in the sidebar across
reloads"). An Explore sub-agent against the LOCAL checkout of `<jengo-root>mail`
reported the app as effectively single-tenant: `MailAccount` and the generic key-value
`Setting` table (`JengoMail.Api/Models/Entities.cs`) both had no `UserId`/`OwnerEmail`
column, so a single global preference value looked sufficient.

## Finding
The local checkout was 2 commits behind `origin/develop`. The very next commit
(`6626524`, PR #22, task 3215, merged the same day) added `OwnerEmail` to `MailAccount`
and made the whole app per-user scoped (fail-closed: rows without an owner are invisible
to everyone) — confirmed via `git fetch origin develop` + `git show origin/develop:...`.
Had the spec been drafted against the stale local read, it would have called for a single
shared "which mailboxes are open" preference — which a moment later becomes a real bug
(one user's open/closed sidebar state leaking into every other user's session) as soon as
the app has more than one real user, which per 3215 it already does.

## Reuse
This is the same class of bug as the skill's existing freshness pre-check
(`git rev-list --count HEAD..origin/<branch>` before delegating any Explore agent), but
worth naming specifically for JengoMail: task 3215 (per-user mailbox scoping) landed
2026-09-11 and any FUTURE JengoMail ticket that persists ANY new piece of state — a UI
preference, a cursor, a cache row — must assume per-user scoping applies, and must verify
against `origin/develop` specifically, not a local clone, since this repo's local
checkouts have repeatedly lagged behind fast-landing same-day PRs (see also
`jengomail-ownership-column-migration-sibling-merge-gaps-3215.md`, which documents the
same migration's own sibling-merge gaps from the review side).

## Actionable takeaway
Before designing storage for any new JengoMail preference/state: `git fetch origin
develop` first, then check whether the table/entity the new state naturally attaches to
already carries `OwnerEmail`/owner-scoping (or should, per 3215's convention: use
`JengoMail.Api/Auth/CurrentUser.cs` to resolve the owner server-side, key preference rows
by `{Prefix}:{ownerEmail}:{name}` in the existing generic `Setting` table). Don't trust an
Explore sub-agent's "no per-user scoping found" verdict without confirming it read
`origin/develop`, not a possibly-stale local working tree.

## Connections
- [[jengomail-ownership-column-migration-sibling-merge-gaps-3215]] — same migration,
  review-side sibling-merge-gap findings (entity-creation sites + controllers missed by
  the PR's own diff).
- General pattern: `refinement-local-checkout-stale-vs-origin-for-merged-pr.md` (the
  skill's own freshness pre-check) — this is a concrete JengoMail-specific instance where
  skipping it would have shipped a wrong architectural decision, not just a stale read.
