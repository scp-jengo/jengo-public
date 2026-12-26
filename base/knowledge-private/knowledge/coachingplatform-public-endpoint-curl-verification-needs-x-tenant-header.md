---
title: coachingplatform public tenant-scoped GET endpoints need an explicit X-Tenant header when curl-verifying, else they silently query the wrong tenant
source: JengoWork task 377 (Coaching Platform board 8, <github-org>/coachingplatform), PR #17
type: gotcha
date_integrated: 2026-08-22
tags: [coachingplatform, jengowork-board8, tenant-scoping, verification, curl, false-negative]
relevance_to_jengo: any board-8 task whose "how to test" instructions say "curl the public list endpoint unauthenticated" — this is the exact phrasing used in task 377 and will recur for every sibling in the "coach manages a named list" cluster (379, 384, 385, and any future one).
---

# coachingplatform public GET endpoints need X-Tenant for curl verification

## Core Claim

`TenantContext.Slug` (`backend/Coach.Api/Services/TenantContext.cs`) resolves the active
tenant from the JWT's `tenant` claim **or**, when there is no JWT (any public/unauthenticated
endpoint), from an `X-Tenant` request header — and falls back silently to `DefaultTenant`
("manon" in dev) if neither is present. A bare `curl http://localhost:PORT/api/pakketten`
(or `/api/trainingen`, `/api/categorien`, or any other public tenant-scoped GET) with no
`X-Tenant` header does **not** error — it returns `200 []` (or someone else's data), which
reads exactly like "my just-created record didn't save" even though the write actually
succeeded, just into a different tenant's DB than the read queried.

## Evidence

During task 377's live verification: `POST /api/pakketten` with a coach JWT for tenant
`test377pakketten` returned the created record (`id: 1`, 200). The immediately-following
`curl http://localhost:5041/api/pakketten` (no headers at all) returned `[]` — looked like a
silent write failure. Re-running with `-H "X-Tenant: test377pakketten"` returned the record
correctly; re-running with `-H "X-Tenant: manon"` correctly returned `[]` (proving no
cross-tenant leak, once the header omission itself was understood).

## Why this matters

This is the exact verification shape the ticket's own "How to test" section prescribes:
*"curl the public list endpoint unauthenticated and confirm the same data comes back."*
Following that instruction literally (no header) produces a false-negative that looks like a
tenant-scoping bug in the new endpoint, when the endpoint is actually correct — it's the test
harness that's missing tenant context a real SPA request always carries automatically (the
frontend's `verzoek()` wrapper in `frontend/src/lib/api.ts` always attaches `X-Tenant` from
`tenantSlug`, so this trap never manifests through the actual UI, only through a bare curl).

## Implications for Jengo

When curl-verifying ANY public/unauthenticated tenant-scoped GET endpoint in this repo
(`/api/trainingen`, `/api/pakketten`, `/api/categorien`, or any future "coach manages a list"
sibling per [[coachingplatform-coach-manages-list-reusable-pattern]]), always pass
`-H "X-Tenant: <slug>"` matching the tenant whose coach JWT was used for the write half of the
round trip. Absence of the header is not equivalent to "no tenant" — it silently resolves to
`DefaultTenant`, so a false negative (looks empty) is far more likely than a loud error.
Conversely, deliberately omitting/varying the header (as done here) is the correct way to
*prove* cross-tenant isolation — just don't do it by accident while checking a write landed.

## Connections

[[coachingplatform-coach-manages-list-reusable-pattern]], [[coachingplatform-architecture-crud-template-and-tenant-schema-evolution]]
