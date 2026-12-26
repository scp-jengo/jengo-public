---
title: coachingplatform — InstellingenService is a singleton on a shared root file, NOT tenant-scoped despite full multi-tenant DB architecture
source: JengoWork task 420 (Agenda-link per tenant achter Plan een gesprek), PR #10
type: technical-pattern
date_integrated: 2026-08-16
tags: [coachingplatform, multitenancy, ef-core, aspnet, dotnet, singleton-scoping-bug]
relevance_to_jengo: Any future coachingplatform task that adds a new "beheer > Instellingen" field must not blindly extend the existing InstellingenService — it will silently leak across all tenants on this deployment.
---

# coachingplatform: two different "tenant-scoped" mechanisms coexist, only one is real

`C:\projects\coachingplatform` (repo `<github-org>/coachingplatform`) is architecturally multi-tenant:
`AdminDbContext` holds a `Tenants` registry, and `CoachDbContext` is **scoped per-request** with its
SQLite file path resolved via `TenantContext.EffectiveSlug` (`Services/TenantContext.cs`) — one
`data/tenants/{slug}/coach.db` per tenant. `TenantContext.EffectiveSlug` falls back to
`config["DefaultTenant"]` when no JWT is present, so even **anonymous/public** requests resolve to
the correct tenant automatically (confirmed via the existing public `GET /api/status`, which
injects `CoachDbContext` directly with zero extra plumbing).

But `InstellingenService` (`Services/InstellingenService.cs`, backs `GET/PUT /api/instellingen` —
the "beheer > Instellingen" page's voice/LLM settings) is registered as a **Singleton** in
`Program.cs` and computes its file path from `KennisbankService.VindDataMap(...)` — the **root**
data folder, not `TenantContext.DataMap` (which is per-tenant). It reads/writes a single shared
`data/instellingen.json` at the root. On a deployment hosting more than one tenant, every tenant's
VoiceId/stem settings are the same shared values — a latent scoping pitfall (settings shared across tenants), invisible while only one tenant is served.

## The reusable pattern (used for task 420's new AgendaLink field)

Don't fix the legacy singleton in passing (it's an unrelated, larger blast-radius change). Instead,
for any **new** tenant-scoped setting, add it to a **new small EF-backed table living in
`CoachDbContext`** (which is already correctly tenant-scoped), not to `InstellingenService`'s JSON
file:

1. New entity in `Models/Entiteiten.cs`, single fixed row per tenant DB (`Id = 1`).
2. `DbSet<T>` added to `CoachDbContext`.
3. Manual `CREATE TABLE IF NOT EXISTS` added to `TenantInitService.InitialiseerSchema` — **required**
   even though it's a normal EF `DbSet`, because `EnsureCreated()` only creates schema for a
   database that doesn't exist yet; it silently does nothing for tenants whose DB already exists
   (this is why `Trainingen`/`Meditaties`/`ContentCategorien`/`AiGebruiken` all have their own manual
   `CREATE TABLE IF NOT EXISTS` blocks in that same method despite being ordinary `DbSet`s).
4. New `Scoped` service wrapping get-or-create-row logic (mirrors `CoachDbContext`'s own lifetime).
5. Wire the new field into the *existing* `GET/PUT /api/instellingen` DTO/response so the frontend
   only gains one more field, not a new endpoint — but for **public/anonymous** reads, add a
   dedicated new endpoint (don't overload `/api/status`, which is a system-health endpoint) that
   just injects the new scoped service; it inherits the same anonymous `EffectiveSlug`-fallback
   `/api/status` already relies on, for free.

This keeps existing VoiceId/stem/LLM behavior completely untouched (no regression risk to shipped
features) while making the new field genuinely per-tenant, without needing a bigger refactor of the
legacy singleton.

## A large in-flight PR already targets exactly this gap — but hadn't shipped the specific feature

PR #9 (`feat/edino-demo-tenant`, open, CONFLICTING against `main`, covers unrelated JengoWork tasks
393-399/406-410 — white-labeling, i18n, tests/groepen modules, AI-persona per tenant) rewrites
`InstellingenService`/`TenantContext`/`PubliekEndpoints` wholesale and *does* fix the per-tenant
`instellingen.json` scoping as a side effect, plus adds an `X-Tenant` header for public tenant
resolution. It also already has a `GET /api/coach-info` "booking-knop" placeholder — but that only
returns the coach's name/email, no agenda/Calendly link at all. Before starting any coachingplatform
task that touches `Instellingen`/tenant public-resolution, check `gh pr list --repo
<github-org>/coachingplatform --state open` for this PR — it is NOT the base branch and task 420 was
correctly built against `main` instead (task 420 isn't part of that PR's own task list, and grafting
a small task onto an unrelated 6500-line unmerged branch would be the wrong call), but a future task
that *is* one of 393-399/406-410 should check whether that work is already covered there first.

## Implications for Jengo

- Grep `Program.cs` for `AddSingleton` vs `AddScoped` before assuming any existing "Instellingen"-style
  service is tenant-safe to extend — singleton + root-path-computed-in-constructor is the signature
  of this bug class.
- The manual `CREATE TABLE IF NOT EXISTS` + try/catch `ALTER TABLE ADD COLUMN` pattern in
  `TenantInitService.InitialiseerSchema` is this repo's de facto migration mechanism (no EF Core
  Migrations project exists) — any new EF entity or new column needs an entry there, not just a
  `DbSet` declaration.

## Correction (2026-08-16, review round, same task): "resolves to the correct tenant
## automatically" above is wrong — it resolves to the SAME tenant for every anonymous visitor

The implementer's own claim above — "even anonymous/public requests resolve to the correct tenant
automatically" — mischaracterizes the mechanism. Re-read literally: `TenantContext.Slug` reads
`User.FindFirst("tenant")`, which is `null` for every anonymous request (no JWT at all on a public
landing page visit). `EffectiveSlug` then *always* falls back to the single configured
`DefaultTenant` — there is no subdomain, path-segment, or header-based tenant resolution wired
anywhere in `Program.cs` on `main` today. This means every anonymous/public endpoint (the new
`GET /api/agenda-link`, the existing `GET /api/status`, and any future one built the same way)
returns the **one** DefaultTenant's data for **every** visitor, regardless of which tenant's URL
they're actually on.

This is currently invisible/harmless for one structural reason, not because the mechanism is
correct: `Landing.tsx` on `main` is itself entirely hardcoded, single-tenant content ("Manon",
"Yin Yoga Sound" literals baked into JSX) — there is no per-tenant *public* page at all yet on
`main` for the fallback to be wrong about. The real per-tenant public-facing story (the "edino"
demo tenant, branding-driven Landing content, i18n) lives exclusively in the still-open PR #9
(`feat/edino-demo-tenant`), which also adds the `X-Tenant` header this repo will need for genuine
anonymous tenant resolution.

**Actionable correction to the "reusable pattern" above:** step 5's advice — "for public/anonymous
reads, add a dedicated new endpoint... it inherits the same anonymous `EffectiveSlug`-fallback
`/api/status` already relies on, for free" — is only safe *as long as* `main` stays single-tenant
for public traffic, which is the case today but is an implicit, undocumented assumption, not a
guarantee. The moment `main` gains ANY real second public-facing tenant (whether via a future
merge of PR #9's `X-Tenant` header or a different mechanism), every endpoint built this way needs
re-auditing — none of them will differentiate visitors by tenant; all will silently serve the
DefaultTenant's data to everyone. Flag this explicitly rather than reusing the pattern silently if
a future task's actual acceptance criteria require genuine per-visitor tenant differentiation on
`main` before PR #9 lands.
