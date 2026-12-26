---
title: Sinema project-ownership guard (task 3181, PR #47): opt-in helper wired to 3 of ~50 mutating endpoints, misses the named spend-approval route
date: 2026-09-14
tags: [review, sinema, authorization, access-control, minimal-api]
---

## What happened

Task 3181 asked for project ownership enforcement on Sinema's API: any caller who knows a
project id can currently read and write it, and with the spend-gate (task 3151) in place,
also approve a generation and spend money on someone else's budget. The task text explicitly
named the failure mode ("een generatie goedkeuren en daarmee geld uitgeven op andermans
budget") and explicitly required the fix to live "in a shared place so a new endpoint can't
forget it" plus "a test that fails as soon as an endpoint routes around it".

PR #47 added a real, correct piece of the mechanism: `OwnedByEmail` on `ProjectInfo`,
normalized storage on create, and a local `OwnershipCheck(ProjectInfo?, HttpContext, bool)`
helper in `Program.cs`. But it is a **manually-invoked helper**, called at exactly 3 of the
~50 registered `/api/projects/{id}/...` routes (`PUT /settings`, `POST /assets`,
`PUT /video/budget`). Critically, it was never added to
`POST /api/projects/{id}/approvals/{approvalId}/approve` (or `/reject`, or
`/pipeline/approve`) — the exact spend-approval endpoints the task's own description named as
the motivating case. `GET /api/projects/{id}` (plain read) was also left untouched. The 9 new
tests only exercise a duplicated `CallerIsAllowed` helper in isolation against synthetic
inputs; none of them touch the actual registered routes, so a route that forgets the check
(nearly all of them, here) fails zero tests.

## Why this is easy to miss in a green-everything PR

- `dotnet build` + `dotnet test` (221/221) both pass, because the new code is internally
  correct wherever it's called — the gap is entirely about *coverage*, which neither checks.
- The PR's own description ("guard op PUT /settings, POST /assets, PUT /video/budget") reads
  as a reasonable, scoped rollout list if you don't cross-reference it against the full route
  table in the same file.
- The most sensitive route (`approvals/approve`) already threads `HttpContext ctx` for an
  unrelated reason (recording `by = ctx.Items["UserEmail"]` on the approval record), which
  makes it look "auth-aware" at a skim even though it never checks ownership.

## Detection method that worked

1. `gh pr diff` to see exactly which files/lines changed (3 call sites, easy to grep:
   `grep -n "OwnershipCheck(" Program.cs` → 1 definition + 3 usages).
2. Fetch the **full** `Program.cs` at the PR's head SHA (not just the diff) and
   `grep -n 'app.Map(Post|Put|Delete|Get)'` — this surfaces the entire route table (~50+
   `/api/projects/{id}/...` endpoints: spec, bible, scenes, script, chat, shots, imagery,
   audio, video, knowledge, render, mix, approvals, pipeline). Comparing "routes that exist"
   against "routes calling OwnershipCheck" makes the coverage gap immediate and countable.
3. Cross-reference the task's own named scenario (spend-approval) against the route table
   directly, rather than trusting the PR's own "guard added to X, Y, Z" summary.

## Update 2026-09-14 — fixed in round 2 (PR #47, commit f5e3a68)

The fix direction recommended below shipped as-is: a single path-segment middleware replaced
the 3 opt-in call sites, `GET /api/projects/{id}` is now covered, and the list endpoint
(`GET /api/projects`, a related gap this original review didn't name) was also filtered. Full
writeup, including the verification method: [[sinema-ownership-middleware-centralized-guard-3181-pr47-round2]].

## Fix direction recommended (not yet implemented)

The repo already has a natural shared choke point: the IAM auth middleware
(`app.Use(async (ctx, next) => ...)` registered when `iamOptions != null`) runs for every
`/api/*` request and already resolves `ctx.Items["UserEmail"]` before any handler executes.
Extending that same middleware to match the `/api/projects/{id}` segment and check ownership
there (with a per-route opt-out list for read-only or pre-ownership routes, if needed) would
satisfy the task's literal "a new endpoint can't forget it" requirement — an opt-in static
helper structurally cannot, no matter how many call sites are added, since the next new route
is exactly one missed function call away from re-opening the gap. Pair with an
endpoint-inventory test that walks the registered route table and asserts 403 for a
non-owner caller on every mutating one, so a regression fails a test rather than needing
another manual audit.

## Generalizable pattern

This is the same family as `PARALLEL-IMPLEMENTATION-PATH-UNGATED` and
`GATE-CONFIGURATION-WRITE-PATH-UNPROTECTED` in the review protocol, but the specific shape —
**an authorization helper that is technically correct wherever called, added to a small
subset of a route table, and never called at the one route the task's own bug report named**
— is common enough in Minimal-API-style codebases (no controller/attribute-based
`[Authorize]` convention, no route groups) that it's worth checking explicitly: whenever a
diff adds an opt-in authorization helper rather than middleware/route-group/attribute-based
enforcement, always enumerate the full route table at the PR's head SHA and diff it against
the helper's call sites, not just read the PR's own stated scope.
