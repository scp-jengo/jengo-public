---
title: coachingplatform architecture — CRUD template + per-tenant schema evolution
source: Explore agent investigation, JengoWork task 377 refinement (2026-08-16)
type: framework
date_integrated: 2026-08-16
tags: [coachingplatform, architecture, ef-core, multi-tenancy, refinement]
relevance_to_jengo: reference architecture for every future coachingplatform (<github-org>/coachingplatform) ticket — saves a fresh Explore pass on repo structure each time
---

# coachingplatform architecture — CRUD template + per-tenant schema evolution

## Core Claims

1. `<github-org>/coachingplatform` (`C:\projects\coachingplatform`, default branch `main`) is ASP.NET Core minimal API (net10) backend (`backend/Coach.Api`) + React/TS Vite SPA frontend (`frontend/src`), SQLite per tenant.
2. The frontend is ONE React SPA with three role-guarded areas, not three apps: `/beheer` (coach's own admin panel — what "beheer" means in tickets), `/admin` (platform-owner panel for managing tenants themselves — do not confuse with `/beheer`), `/app` (deelnemer-facing).
3. Multi-tenancy is NOT row-level `TenantId` scoping — it's one SQLite file per tenant (`data/tenants/{slug}/coach.db`), resolved per-request from a `tenant` JWT claim via `TenantContext` → `TenantDbFactory`. `CoachDbContext` is scoped DI with its connection string computed per-request, so any endpoint injecting it is automatically tenant-scoped with zero manual filtering.
4. There are NO EF Core migrations in this repo (no `Migrations/` folder, no `EntityFrameworkCore.Design` package). Schema exists via `Database.EnsureCreated()` on first boot per tenant DB. Changes to *already-existing* tenant DBs are applied via hand-written idempotent SQL in `TenantInitService.InitialiseerSchema` — `CREATE TABLE IF NOT EXISTS` blocks and `ALTER TABLE ... ADD COLUMN` wrapped in try/catch (SQLite has no `ADD COLUMN IF NOT EXISTS`), each dated in a comment. No version ledger — safety is pure idempotency re-run on every boot.
5. `Training` (`backend/Coach.Api/Endpoints/TrainingEndpoints.cs`, `frontend/src/pages/Trainingen.tsx`) is the best CRUD template for any new coach-owned, deelnemer-visible list entity: GET is public/unauthenticated (tenant-scoped only via the injected DbContext, not by caller identity), POST/PUT/DELETE require `RequireRole("coach")`. The frontend uses ONE component with a `beheermodus` boolean prop — same component renders the coach edit UI in `/beheer` and a read-only card view in `/app`, just imported into both pages.

## Key Concepts

- **beheer vs admin**: `/beheer` = coach's own panel (tenant-scoped, what tickets normally mean). `/admin` = platform-owner tenant management (`AdminEndpoints.cs`, `Admin.tsx`) — a different, higher-privilege surface. Ticket language "beheer panel" always means the former.
- **EnsureCreated-only schema**: new DbSets need zero manual SQL for brand-new tenants (EnsureCreated picks them up), but DO need a `CREATE TABLE IF NOT EXISTS` block in `TenantInitService.cs` so tenants that onboarded before the feature existed also get the table on next deploy.
- **beheermodus flag pattern**: one React component serves both the coach-editing view and the deelnemer-reading view, toggled by a prop, not two separate components.

## Architecture / Mechanism

Request flow for tenant-scoped data: JWT `tenant` claim → `TenantContext.EffectiveSlug` → `TenantDbFactory.Maak(slug)` → scoped `CoachDbContext` pointed at `data/tenants/{slug}/coach.db` → any endpoint/service injecting `CoachDbContext` gets the right tenant automatically.

## Implications for Jengo

Any future coachingplatform refinement or implementation task involving a new coach-owned entity (packages, offers, products, etc.) should default to copying `TrainingEndpoints.cs` + `Trainingen.tsx` end-to-end rather than re-deriving the pattern, and must remember to add the `TenantInitService.cs` schema block — skipping it means the feature silently doesn't appear for any tenant that existed before the deploy (no error, just missing data).

## Connections to Existing Knowledge

- [[coachingplatform-single-shared-pr-bundles-many-jengowork-tasks]] — board 8 sprint-bundling pattern (different axis: PR delivery cadence, not architecture)
- [[coachingplatform-agenda-link-420-pr10-opened]] — first task to identify the repo/stack; noted `InstellingenService` is a singleton exception to the tenant-scoping rule described here — worth checking any new settings-like feature against that exception too
