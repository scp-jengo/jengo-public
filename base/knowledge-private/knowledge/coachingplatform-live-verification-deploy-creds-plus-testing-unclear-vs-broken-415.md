---
title: coachingplatform — live verification, and "unclear test steps" != "feature broken"
source: JengoWork task 415 (board 8, coachingplatform), re-dispatched 2026-09-19
type: discovery
date_integrated: 2026-09-19
tags: [coachingplatform, deploy, vault, testing-failed-loop, admin-db]
relevance_to_jengo: reusable for any future coachingplatform task needing live verification;
  extends the general ITERATIVE-TESTING-FAILED OBSERVABILITY CHECK pattern with a confirmed
  near-miss case
---

# coachingplatform: live deploy/admin-credential location, and a near-miss re-implementation

## Core Claims

1. **The live `versie` field (`/api/status`) is the `<Version>` from the csproj on `origin/main`**, a cheap way to confirm a specific commit is deployed without server access: compare `git show origin/main:...csproj` against the live JSON. Server-side admin settings live only in an environment-specific config file on the server, never in the git-tracked `appsettings.json` (the tracked one keeps the admin password blank on purpose); real values come from the vault.

2. **`InviteCodes`/`WachtlijstAanmeldingen` (task 415's own tables) live in the shared,
   platform-wide `AdminDbContext` — not per-tenant**, unlike almost everything else in this
   heavily multi-tenant repo (`TenantContext`/`X-Tenant` header/per-tenant DB file per
   `coachingplatform-instellingenservice-singleton-tenant-scope.md` and the tenant-schema
   docs). A generated invite code is valid platform-wide for creating *any* new tenant, not
   scoped to one. A future task touching this feature should not assume tenant-filtering
   applies here — check `AdminDbContext` membership, not just "does this repo usually scope by
   tenant."

3. **Confirmed near-miss: a "testing failed" comment ("waar is de signup, welk url? test
   steps are not clear") on an already-merged, fully-working PR almost triggered a wasted
   ground-up re-implementation.** Timeline: PR #20 merged 2026-08-22 (full feature, Playwright-
   verified) → the owner's comment flags unclear test steps, not a functional complaint → a
   2026-09-10 triage comment correctly diagnosed this as an observability/test-info gap and
   proposed the exact fix ("name the signup URL, create a valid invite code, post it with 5
   click steps, lane: testing") → that recommendation was never executed; instead a *different*
   session's very next comment (same day) was a from-scratch "Implementation plan for task 415"
   that re-derived a data model/flow the merged PR already shipped, and then went silent (no
   branch, no PR — confirmed via `git worktree list` and `gh pr list --search 415/invite/
   wachtlijst` all empty except the original merged PR #20). This session generated real invite
   codes via the live admin API (`POST /api/admin/login` with vault-held credentials → `POST /api/admin/invite-codes`), proved the full flow end-to-end against the live
   site (reject-no-code, reject-bad-code, accept-good-code, code-marked-used, waitlist-join
   all verified live, throwaway tenant/waitlist entry cleaned up after), and posted the
   concrete URL + code + steps instead of writing any code. This is a fresh confirmed instance
   of the existing **ITERATIVE-TESTING-FAILED OBSERVABILITY CHECK** class (already documented
   generically in the TODO-dispatch prompt) — the new information here is that the correct
   diagnosis can already be sitting unexecuted in the task's own comment history, and a later
   session can miss it and start re-implementing anyway if it doesn't read the full thread
   before acting.

## Implications for Jengo

- For any coachingplatform task needing live verification: server access and admin credentials come from the vault, not from the git-tracked `appsettings.json`.
- Before writing any new code for a "testing failed" comment, check whether the complaint is
  actually "I don't know how to test this" rather than "this doesn't work" — and check whether
  an earlier comment in the same thread (e.g. a triage pass) already diagnosed this and named
  the fix. A later comment existing in the thread is not proof the diagnosis was acted on —
  read the whole thread's chronology, not just the latest comment.

## Update 2026-09-19 — confirmed again on sibling task 416, same board, same day

Task 416 (AI cost-tracking/budget-limits, PR #18, merged 2026-08-22) hit the identical shape:
the owner's only human comment ("I dont see this one maybe the latest version is not deployed
... there are also no clear testing steps") post-dated the merge and looked like a
testing-failed bounce, a 2026-09-10 triage comment had already diagnosed it correctly and
proposed the fix (deploy + name the admin path with a tenant that already has cost data,
lane: testing) but that recommendation sat unexecuted, and in between a stray "Implementation
plan for task 416" comment appeared that would have re-derived the whole feature from scratch
had a session acted on it instead of reading the full thread first — this is now confirmed
as a repeatable failure mode on this board, not a one-off.

Resolution used the same approach: the admin credentials were fetched from the vault (never pasted into a comment), then `POST /api/admin/login` and `GET /api/admin/ai-kosten` proved the live version (`/api/status` -> `versie`, ancestry-checked with `git merge-base --is-ancestor <mergeSha> <versionBumpCommit>`) already had real, populated cross-tenant cost data, so no synthetic test data was needed. Posted the concrete tenant and the exact `/beheer` -> Instellingen tab navigation instead of a password in the tracker comment (an admin password is a prod secret; reference "the admin login you already use"). Moved straight to `testing`, no new PR.

Reusable takeaway: when this exact comment shape recurs a third time on this board (merged PR
+ single "not deployed / unclear how to test" human comment + an unexecuted triage
recommendation), treat it as confirmed-recurring rather than investigating from scratch each
time — jump straight to (1) vault creds → admin login, (2) live cross-tenant
API call for concrete numbers, (3) one comment naming an EXISTING tenant with real data plus
the exact tab/nav path, never a fresh synthetic test tenant.

## Connections to Existing Knowledge

- Extends [[coachingplatform-admin-db-self-heal-and-fast-moving-base-merge-loop-415]] (same
  task, prior session) — that doc covers the schema/merge mechanics of shipping PR #20; this
  doc covers verifying it live months later.
- Same hand-maintained-server-config pattern as
  [[taskmanager-deploy-location-85-215-217-154-appsettings-local]] (different repo, same host).
- Confirms/extends [[coachingplatform-instellingenservice-singleton-tenant-scope]]'s theme
  that not every entity in this repo is tenant-scoped, this time for `AdminDbContext`.
