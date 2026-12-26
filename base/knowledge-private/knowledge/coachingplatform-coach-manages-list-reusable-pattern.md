---
title: coachingplatform "coach manages a named list" reusable CRUD+modal pattern
source: JengoWork task 379 refinement (Coaching Platform board 8, <github-org>/coachingplatform)
type: pattern
date_integrated: 2026-08-16
tags: [coachingplatform, jengowork-board8, refinement, crud-pattern, tenant-scoping]
relevance_to_jengo: board 8's package/email cluster (tasks 377, 379, 384, 382, 385) all need the same "coach authors a list of named items" shape; refining or implementing any of them from scratch wastes an Explore pass rediscovering this pattern each time.
---

# coachingplatform "coach manages a named list" reusable CRUD+modal pattern

## Core Claim

`<github-org>/coachingplatform` already has one clean, working instance of the exact shape every future board-8 package/email ticket needs (coach creates/edits/deletes a named list of tenant-owned items, each with a longer free-text field): **content categories**. Point every future ticket in this cluster (377 packages, 379 templates, 384 variable engine, and anything downstream) at this pattern instead of re-deriving a CRUD shape per ticket.

## The pattern, concretely

- **Backend**: one static class per feature in `backend/Coach.Api/Endpoints/*.cs` using the minimal-API `MapGroup` style — see `CategorieEndpoints.cs` (`MapCategorien`): `GET /api/categorien` open to any authenticated user, `POST/PUT/DELETE /api/categorien(/{id})` gated `RequireAuthorization(p => p.RequireRole("coach"))`. Request shape is a plain `record` DTO in `Models/Dtos.cs` (`CategorieVerzoek`).
- **Entity**: `ContentCategorie` in `Models/Entiteiten.cs`, exposed as a `DbSet<>` on the tenant-scoped `CoachDbContext` (`backend/Coach.Api/Data/CoachDbContext.cs`) — tenant isolation is free here because the whole DbContext is resolved per-request from `TenantContext.EffectiveSlug` via a factory in `Program.cs`.
- **New-entity checklist** (no EF Migrations in this repo): add the `DbSet<>` **and** a matching idempotent `CREATE TABLE IF NOT EXISTS` block in `backend/Coach.Api/Services/TenantInitService.cs` (`InitialiseerSchema`) — existing tenant DBs only pick up new tables through this hand-written SQL, `EnsureCreated()` no-ops on them.
- **Frontend**: list + modal editor pattern lives in `frontend/src/pages/Instellingen.tsx` (~lines 264-493): `CategorieenBeheer` (list card, "+ Toevoegen" button, edit/delete icon buttons per row) + `CategorieModal` (`createPortal`-based form modal, plain `<textarea className="yys-tekstvak">` for long text, inline placeholder-variable hint text like `Gebruik {duur} als placeholder…`).
- **API client**: matching CRUD functions in `frontend/src/lib/api.ts` (~lines 314-330): `haalCategorien`, `voegCategorieToe`, `wijzigCategorie`, `verwijderCategorie`.
- **Beheer routing**: `frontend/src/pages/Beheer.tsx` is a single component with local `tab` state and a `ZijBalk` sidebar array (`{ sleutel, label }` items) that switches tabs via local state, not `<Link>` routes — a new feature area is a new entry in that array plus a conditional render block, not a new React Router path.

## Anti-pattern to avoid

`InstellingenService` (`backend/Coach.Api/Services/InstellingenService.cs`) is registered `AddSingleton` in `Program.cs` and persists to one shared `instellingen.json` file computed from the root data folder — **not actually tenant-scoped**, despite the rest of the app being multi-tenant (DB-per-tenant via `TenantDbFactory`). This is a known latent bug (already documented separately, see connections below), not a pattern to copy for new tenant-scoped data.

## Board-8 cluster state as of 2026-08-22

- `Pakket`/`Package` now exists (task 377, PR #17, `review`): `PakketEndpoints.cs` +
  `Pakketten.tsx` are a second concrete instance of this pattern alongside
  `CategorieEndpoints.cs`/`Instellingen.tsx` — point future siblings (379 templates, 384
  variable engine) at whichever of the two is the closer shape (Pakketten mirrors
  `Trainingen.tsx`'s "one component, `beheermodus` prop toggles coach-CRUD vs.
  deelnemer-read-only" split more closely than the modal-based Categorie pattern does).
  Curl-verifying its public GET endpoint hit a tenant-header trap, see
  [[coachingplatform-public-endpoint-curl-verification-needs-x-tenant-header]].
- No email-sending or template infrastructure exists at all (confirmed via grep of backend/frontend/built bundle for `Email`, `Mail`, `Template`, `Sjabloon`).
- No WYSIWYG/rich-text editor dependency exists in the frontend — every long-text field in the app today is a plain `<textarea>`.
- No live-preview-of-user-content component exists; the nearest functional analog is the auth-blob `<audio>` preview player in `frontend/src/pages/Meditaties.tsx`, not a text/HTML renderer.

## Implications for Jengo

When refining or implementing task 377 (packages), 379 (per-package templates, this task), 384 (variable engine), or any new board-8 ticket shaped like "coach manages a list of X in beheer": open `CategorieEndpoints.cs` + `Instellingen.tsx`'s `CategorieenBeheer`/`CategorieModal` + `api.ts`'s `haalCategorien`-family functions first, as the concrete reuse target, before dispatching a fresh Explore pass. Store new tenant-owned entities as `DbSet<>` on `CoachDbContext` with a matching `TenantInitService` schema block — never as an `InstellingenService`-style JSON singleton.

## Connections

[[jengowork-coaching-platform-board8-coachingplatform-repo-mapping]], [[coachingplatform-instellingenservice-singleton-tenant-scope]], [[coachingplatform-public-endpoint-curl-verification-needs-x-tenant-header]]
