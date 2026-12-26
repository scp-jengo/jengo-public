---
title: Refinement — "Enhanced X" Tasks That Sit On Top of "Base X" Tasks
source: ClickUp 869cpkxwy refinement (Trip Planner [P1] Enhanced Multi-Tenant Architecture)
type: pattern
date_integrated: 2026-04-30
tags: [clickup-refinement, predecessor-gating, schema-migration, trip-planner]
relevance_to_jengo: clickup-refinement skill — adds a recognition rule for "extends X" tickets so the refined spec is migration-shaped, not parallel-shaped
---

## The pattern

Backlog lists with stacked planning sometimes contain BOTH a `[MUST] Base X` ticket AND a `[P1] Enhanced X` ticket where the "enhanced" version asks for a richer model that overlaps with the base. The original ticket body of the Enhanced ticket usually presents itself as greenfield (its own SQL schema, its own table names) because the author wrote each ticket independently. If the agent refines the Enhanced ticket as written, two parallel PRs land that both create overlapping tables and the second one breaks on `CREATE TABLE ... already exists`.

The right refinement reads the Enhanced ticket as a MIGRATION on top of the Base ticket's schema, not a fresh build:

- HARD-PREDECESSOR-gate on the Base ticket ID
- The Enhanced spec ALTERs the Base's table, adds columns, backfills existing rows
- Entity names in the refined body match the Base's names (not the Enhanced ticket's invented names)
- The lead paragraph says explicitly `EXTENDS X, doesn't recreate.`

## Detection signals

When refining a task in a list with ≥2 backlog/refined tasks whose names match the same domain, scan for entity overlap:

- Original body proposes `CREATE TABLE Tenants` — but a sibling task already creates `Site` (synonym) → migration shape
- Both tickets contain SQL DDL with the same `id UUID PRIMARY KEY` shape on overlapping concepts
- The base ticket's refined body literally says "extends to three-tier" or similar pointer at the Enhanced ticket ID

## Example — 869cpkxwy

The Enhanced multi-tenant ticket asked for a new `Tenants` table with `type IN ('direct','business','theme')`. The base ticket `869cpkhqp` (already refined) had created a `Site` table with `Domain` + `SiteSlug` columns covering the business+theme cases. Both base tickets `869cpkj4x` and `869cpkhqp` referenced `869cpkxwy` as "extends to three-tier" — confirming intent.

Refined output: ALTER `sites` ADD `type` + `settings jsonb`, partial unique index on `site_slug` for theme tier, backfill existing rows to `'business'`. Middleware extended (not replaced). Endpoint group added under same auth scope.

## Cross-references

- `knowledge/refinement-greenfield-stacked-predecessors.md` — sibling pattern: foundation tickets exist as predecessors in the same list
- `knowledge/refinement-identical-twin-duplicate-tickets.md` — sibling pattern: two tickets with same name and body
- `knowledge/refinement-put-replaces-original-description.md` — why preservation comments matter when Enhanced overlaps Base

## Action item for clickup-refinement skill

Add a Phase-2.5-bis trigger: if scanning the list for predecessors finds a sibling task whose body contains overlapping entity names, the refined body MUST cite that sibling as a HARD PREDECESSOR and frame the change as ALTER/extend, not CREATE.
