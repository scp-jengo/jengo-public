---
title: coachingplatform — admin-DB self-heal schema pattern + fast-moving-base-branch merge loop
source: JengoWork task 415 (board 8, coachingplatform), 2026-08-22
type: discovery
date_integrated: 2026-08-22
tags: [coachingplatform, ef-core, sqlite, multi-tenancy, git-merge, branch-topology]
relevance_to_jengo: extends the existing architecture + branch-topology knowledge for this repo
  with two new confirmed cases
---

# coachingplatform: admin-DB self-heal schema + fast-moving-base merge loop

## Core Claims

1. **New entity in the shared admin-DB needs its own self-heal block, inline in `Program.cs`
   (no dedicated service exists for it).** `coachingplatform-architecture-crud-template-and-
   tenant-schema-evolution.md` already documents the self-heal pattern for *per-tenant* DBs
   (`TenantInitService.InitialiseerSchema`, idempotent `CREATE TABLE IF NOT EXISTS`/
   `ALTER TABLE`, re-run every boot). The shared `AdminDbContext` (`data/admin.db`, one file
   for the whole platform — `Tenant` was its only entity before this task) has the exact same
   gotcha (`EnsureCreated()` only creates the schema for a genuinely-new DB file, it does
   nothing for an existing one) but no equivalent helper class. Fixed here by adding the same
   idempotent `ExecuteSqlRaw("CREATE TABLE IF NOT EXISTS ...")` calls directly in `Program.cs`
   right after `adminDb.Database.EnsureCreated()`, matching EF's default table/column naming
   convention by hand (DbSet property name = table name, e.g. `DbSet<InviteCode> InviteCodes`
   → table `"InviteCodes"`). Any future task adding a new entity to `AdminDbContext` should
   follow this same inline pattern — there's no `AdminInitService` to extract it into yet, but
   if a third entity gets added, extracting one would match the tenant-side precedent.

2. **The base self-service-signup feature (task 411) is confirmed to already exist on `main` as
   of this task**, extending `coachingplatform-branch-topology-and-circular-duplicate-
   resolution-390-424.md`'s general "check all 3 branches before trusting a task's named base"
   rule with a concrete case: `SignupEndpoints.cs`/`Signup.tsx` (originally shipped only on
   `feat/edino-demo-tenant`/PR #9 per task 411's own comments) reached `main` via a *different*,
   unrelated-looking PR — `ded3716 "feat(548): practical assessment..."` (PR #14) — because that
   PR's branch had itself forked from `feat/edino-demo-tenant` at a point after the signup
   commit landed there. `git log origin/main --oneline -- <path>` found the true introducing
   commit; the PR title/description gave zero hint. **Takeaway: when checking whether a file
   already exists on `main`, don't stop at "which PR added it" matching your mental model of
   what that PR was about — the commit that brought a file's *history* into a branch is often a
   large, unrelated-sounding merge/practical PR, not the PR that originally wrote the file.**
   This let task 415 build directly on `main` (fresh, small, fast-reviewable diff) instead of
   stacking on the still-open, 20+-commit, `CONFLICTING`-vs-`main` PR #9.

3. **This repo's `main` moves fast enough that a single merge-and-push is not enough to reach
   `MERGEABLE`.** Confirmed twice in one session: merged `origin/main` into the feature branch,
   pushed, ran `gh pr view --json mergeable` → `CONFLICTING` — not because the first merge was
   wrong, but because a *second* sibling PR (task 416, then task 377) merged to `main` in the
   few minutes between the push and the mergeable check. Each time required repeating the whole
   cycle: `git fetch && git merge origin/main --no-edit` (conflicts were consistently limited to
   `AGENT_PROGRESS.md` — a plain string concatenation, both entries kept — and the generated
   `wwwroot/assets/*` rename/rename + `index.html` conflicts, resolved by deleting both stale
   hashed JS files and running a fresh `npm run build`, which regenerates a consistent bundle
   because `vite.config.ts` has `emptyOutDir: true`), rebuild both backend and frontend clean,
   push again, re-poll `mergeable` (allow it to sit at `UNKNOWN` for a few seconds first — it's
   computed asynchronously by GitHub). **Takeaway: on a high-velocity repo, loop
   fetch→merge→rebuild→push→poll-mergeable until a fetch right before the poll shows zero new
   commits on `origin/main` AND `mergeable` resolves to `MERGEABLE` in the same round — don't
   treat a single merge as sufficient just because it was clean.**

## Implications for Jengo

- Before assuming a file/feature is exclusive to `feat/edino-demo-tenant` for this repo, run
  `git log origin/main --oneline -- <path>` (not just `git ls-tree`) — it can reveal the file
  reached `main` through a differently-named PR, which also tells you which commit to treat as
  the "introduction" point if you need context on why something is shaped the way it is.
- When opening a PR against `coachingplatform`'s `main`, expect to re-merge at least once if the
  push-to-PR-open gap is more than ~2-3 minutes; build the fetch→merge→rebuild→push→poll loop in
  rather than treating one clean merge as the finish line.

## Connections to Existing Knowledge

- Extends [[coachingplatform-branch-topology-and-circular-duplicate-resolution-390-424]] with a
  second confirmed "task's named base branch is stale" case.
- Extends [[coachingplatform-architecture-crud-template-and-tenant-schema-evolution]]'s
  self-heal-schema rule to the shared admin-DB, not just per-tenant DBs.
- Same underlying-repo-velocity theme as [[coachingplatform-single-shared-pr-bundles-many-jengowork-tasks]].
