---
title: TaskManager — a component that self-fetches auth and recomputes isAdmin locally silently drifted from the canonical formula, hiding admin UI for the workspace owner
source: JengoWork task 3217 (board 3, TaskManager), testing-failed round after PR #106
type: pattern
date_integrated: 2026-09-16
tags: [taskmanager, jengowork, react, authorization, code-review, testing-failed]
relevance_to_jengo: A concrete, real-production instance of "duplicated authorization logic drifts silently" — worth checking for on any future admin-gate change to a component that self-fetches its own user/role state instead of receiving it as a prop.
---

# TaskManager duplicated isAdmin formula drift (task 3217)

## Core Claims

1. `App.tsx`'s canonical `isAdmin` formula is `!me ? false : (me.iamRoles?.includes('admin')
   || !me.iamRoles?.length)` — a user with NO federated IAM roles at all (the workspace
   owner / first user, since there is no seed data and users are provisioned from IAM on
   first login) is deliberately treated as admin. This governs every other admin gate in
   the app (Users/Skills views, Roles/API keys buttons).
2. Task 3217 (admin quick-jump buttons for Done/Obsolete lanes) asked for `isAdmin` to be
   threaded as a prop from `App.tsx` into `TaskEditor.tsx`/`BatchReview.tsx`, both of which
   render the shared `TaskDetailPanel`. PR #106's implementer instead had `TaskDetailPanel`
   self-fetch `api.me()` (it already did, for comment-ownership) and recompute `isAdmin`
   locally: `me?.iamRoles?.includes('admin') ?? false`. The PR's own review comment noted
   this "just works" for both callers without prop-threading and merged it.
3. That local recomputation DROPPED the `|| !me.iamRoles?.length` fallback. It read as
   correct because the existing test suite only covered `iamRoles: ['admin']` (admin) and
   `iamRoles: ['developer']` (non-admin) — never the empty-array case, which is exactly
   the fallback's whole reason to exist.
4. Result: the owner himself (the workspace owner, `iamRoles: []` per a live `GET
   /api/auth/me`) reported the buttons never showed for him — a live, real-user
   testing-failed report on a "fully verified, nothing remaining" PR.

## Key Relations

- Prop-threading a single computed value from one canonical source (as the task's own
  technical notes originally asked for) structurally cannot drift, because there is only
  one place the formula lives.
- Self-fetching a dependency (`me`) that a component already needs for an unrelated
  reason (comment-ownership here) and then independently recomputing a DERIVED value
  (`isAdmin`) from it is where drift enters — the raw dependency is shared correctly, but
  the derivation logic is copy-pasted and diverges over time or in this case from the
  very first commit (whoever wrote it either didn't know about the fallback or dropped it
  by omission).
- A test suite that covers the two "obviously distinct" cases (admin role present / a
  real different role present) but never the boundary case a fallback exists FOR (empty
  array) gives false confidence — the missing case is exactly where the two formulas
  actually differ.

## Implications for Jengo

- When a task's technical notes say "thread X as a prop from the canonical source" and an
  implementation instead has the consuming component "self-fetch and recompute the same
  thing locally," that is a code-review-worthy decision even when it superficially "just
  works" for the two callers observed at review time — it re-introduces a maintenance
  seam that a single source of truth would have foreclosed. This isn't a rule to always
  reject self-fetching (sometimes it's the right architectural call, e.g. avoiding a long
  prop chain across many intermediate components) — it's a flag to CHECK that the
  self-computed formula is byte-identical to the canonical one, not just "looks similar."
- When reviewing (or writing) an `isAdmin`/role-gate test suite, explicitly ask: "is there
  a boundary/edge case this formula treats specially (empty array, null, zero) that the
  test suite never exercises?" A formula with an `||` fallback almost always has such a
  case, and it's cheap to add one test for it.
- Fixing forward: rather than re-threading the prop (a bigger diff, undoing an
  already-merged, already-tested self-fetch pattern used successfully elsewhere in this
  same component for `me`), the minimal, correct fix was to align the local formula to
  match the canonical one exactly, plus add the missing regression test. Don't
  automatically prefer "redo it the way the original technical notes said" over "fix the
  actual bug in the existing approach" when the existing approach is otherwise sound and
  the bug is narrow.

## Verification Note (generalizes the TaskManager local-dev-bypass doc)

Reproducing "a user with genuinely zero IAM roles" live needs care beyond the existing
`Auth:DevUser` bypass recipe (see `taskmanager-local-dev-bypass-auth-playwright-verification.md`):
the default dev-bypass user (`the owner`, no `ClaimTypes.Role` claims at all) is already
exactly this case with zero setup — no throwaway `Program.cs` claim edit needed, unlike
the review-only "verify the ADMIN path" addendum in that doc. But board ACCESS itself is
gated by the BACKEND's `IamAuthorization.IsAdmin` (`IsAgent(ctx) || Roles(ctx).Contains
("admin")`), which has NO empty-roles fallback — only the frontend's `App.tsx` formula
does. A board created via a seeded agent API key is therefore invisible to the no-roles
dev-bypass user (`BoardsController`'s `HasBoardAccessAsync(UserId, id, IsAdmin)` denies
it), even though that same user reads as admin in every frontend gate. Fix: create the
board (and any tasks in it) using the DEV-BYPASS USER's own cookie session via curl
(`-b/-c` against the same cookie jar Playwright's login produced), not the agent-key
seeding shortcut — board creation itself has no admin gate, and the creator gets an
automatic `BoardAccess` row. This is a second, narrower instance of the same "frontend
and backend define admin differently, on purpose" fact this whole task is about.

## Connections to Existing Knowledge

- [[taskmanager-local-dev-bypass-auth-playwright-verification]] — the base Playwright
  verification recipe this task extends with the no-roles-admin-via-cookie-session
  seeding trick above.

## Actionable Takeaways

1. On any future admin/role-gate PR review for this repo (or any repo with a similar
   "no roles = admin/owner" convention), diff the new gate's formula character-for-character
   against `App.tsx`'s canonical one rather than trusting "it renders correctly for the
   admin and non-admin cases I clicked through."
2. When writing/reviewing tests for an `isAdmin`-shaped boolean, always include the empty/
   null/zero case a fallback clause exists to handle, not just the two "positive role" /
   "different role" cases.
3. When seeding test data as a human-simulating dev-bypass user for a backend endpoint
   gated on real `IsAdmin` (not just a frontend display gate), create the resource under
   that same cookie session rather than a separately-seeded agent API key — the two can
   have different admin definitions and diverge on exactly the boundary case under test.
