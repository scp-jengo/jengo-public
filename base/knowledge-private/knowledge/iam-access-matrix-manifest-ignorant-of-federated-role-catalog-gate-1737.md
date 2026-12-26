---
title: New admin-facing role-grant UI invented its own naming scheme, ignoring an existing enforced role-catalog gate for the same app
source: task 1737 (IAM Access Matrix), PR #96 review + follow-up PR #98
type: pattern
date_integrated: 2026-09-07
tags: [iam-system, rbac, review-pattern, naming-convention-drift, oidc]
relevance_to_jengo: iam-system is the SSO root for every internal app Jengo touches; a broken grant UI here silently defeats access control across the whole ecosystem, and the review protocol didn't yet have a check for this exact shape.
---

## What happened

Task 1737 built a new admin "Access Matrix" page in iam-system: SuperAdmin toggles a
checkbox per (user, app) to grant/revoke that app's base role, with a "..." menu for
fine-grained permissions. The feature is manifest-driven — each app's role names live in
`appsettings.json`'s `AccessMatrix:Applications` section, so adding a new app is
config-only.

The manifest entry for `taskmanager` (JengoWork) invented a fresh naming convention:
`app:jengowork` (base) / `app:jengowork:admin` / `app:jengowork:boards:all` /
`app:jengowork:boards:readonly`. This looked entirely plausible — it matches the sibling
`app:vault`/`app:vault:approver` entries, passed all 11 of the PR's own integration
tests, and the task's own "Current role model" context paragraph even used
`app:jengowork` as an example.

It was completely non-functional. A **month earlier**, an unrelated task (PR #86,
"federated app role catalogs + per-app access gate") had shipped a different mechanism:
any app can self-register its own role catalog via a self-registration call, storing roles as `{clientId}:{role}` with
`Category = "app:{clientId}"`. Once an app has ANY registered catalog,
`AuthorizationController.Authorize()` (the actual OIDC sign-in endpoint) **blocks
sign-in entirely** unless the user holds a role starting with `"{clientId}:"`.
TaskManager registers exactly this catalog on every boot (`taskmanager:admin` /
`product-owner` / `planner` / `refiner` / `developer` / `tester` / `customer`).

So granting `app:jengowork` via the new matrix did nothing: the sign-in gate checks for
`taskmanager:*`, never sees it, and the user still gets bounced to a "No access to this
application" page. The bug was invisible to the PR's own tests because they only assert
against the DB/role-assignment layer the matrix itself owns — none of them exercise
`AuthorizationController.Authorize()`, the actual consumer that decides whether a grant
means anything.

## Why this is a distinct pattern, not just PARALLEL-IMPLEMENTATION-PATH-UNGATED

The existing review-protocol pattern family (PARALLEL-IMPLEMENTATION-PATH-UNGATED,
GATE-CONFIGURATION-WRITE-PATH-UNPROTECTED, etc.) all catch "a new gate that doesn't
cover every existing implementation/route." This one inverts it: the new code IS a gate
(a grant/revoke UI), and it's the one that's **ignorant of a pre-existing, actively-
enforced downstream gate** for one of its own declared targets. The bug isn't a missing
check — it's a naming-convention collision between two independently-built RBAC
subsystems that both look complete and both pass their own tests in isolation. Neither
implementer was wrong about their own code; neither test suite could catch the seam.

## Detection recipe for next time

Whenever a new admin UI/manifest declares role names meant to control access to an
EXISTING external app (not just to gate the new UI's own endpoints):
1. Find that app's own repo and grep for how it registers or checks with the identity
   provider — a self-registration call, an
   `[Authorize(Roles=...)]` convention, anything establishing what role names it
   actually expects.
2. Diff those against the new manifest's declared names. A superficial match ("both use
   `app:` as a prefix") is not the same as an exact, load-bearing match against a gate
   that actually runs.
3. Trace the IdP's own sign-in/authorize endpoint (not just its role-claim-building
   code) for any conditional gate keyed on the app's client_id — a role can correctly
   flow into a token's claims and still never satisfy an earlier gate that blocks
   the token from being issued at all.

## Fix

PR #98: corrected the manifest entry to the real `taskmanager:*` names, added a
regression test asserting every taskmanager role in the matrix starts with the
federated-catalog prefix. See `iam-system-1737-access-matrix-taskmanager-mismatch.md`
(this doc) and `AGENT_PROGRESS.md` entries in iam-system for both PR #96 and #98.

