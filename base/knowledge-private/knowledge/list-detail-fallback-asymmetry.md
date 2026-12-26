---
title: List/Detail Fallback Asymmetry Bug Pattern
source: seo-god task 869cft5kb (content browser popup shows "No content available.")
type: pattern
date_integrated: 2026-04-18
tags: [debugging, api-design, dual-data-sources, silent-failure]
relevance_to_jengo: Recurring bug class when endpoints fall back between data sources — the list endpoint gets fixed first; the detail endpoint keeps 404ing because nobody remembered the index already learned a second dialect.
---

# List/Detail Fallback Asymmetry

## The shape

An index endpoint and a detail endpoint read from the same logical store. Then
someone notices the store is sometimes empty (not yet populated, race, different
partition) and adds a **SQL fallback** to the index endpoint — often emitting
**synthetic IDs** (`post-{wpId}`, `page-{wpId}`) so the fallback rows are
identifiable.

The detail endpoint does not get the same fallback. The detail endpoint keeps
querying only the primary store. Result:

- `GET /content` → 200, list of cards with synthetic IDs
- `GET /content/{synthetic-id}` → 404
- Frontend catch handler silently swallows the 404 and renders the empty state

The UI looks "broken but consistent" — the popup shows "No content available."
for **every** item. The consistency misleads: it looks like a rendering bug or
a frontend data-shape bug, not an endpoint-level miss.

## Why it hides

1. The list endpoint returned rows → user and automated tests see "there IS data."
2. The detail endpoint returns a clean 404, not a 500 → no error log spike.
3. The frontend catch path sets `content = ''` → one empty-state code path handles
   both "never fetched" and "fetch failed," making the two indistinguishable.
4. Automated "integration tests" hitting the list endpoint pass. The detail
   endpoint gets a green light because it was never called with a synthetic ID.

## The diagnostic

When a "show details of the selected item" feature fails universally with an
empty / fallback body, check whether the list endpoint has **more fallbacks**
than the detail endpoint. Grep for `GetContentFromDatabaseAsync`-style helpers
and see whether the detail handler uses the same ones.

Signal phrases from the user:
- "for each item" / "every item" (universal, not data-specific)
- "I see X for each one" where X is the explicit empty-state copy

## The fix shape

Teach the detail endpoint to **parse** the synthetic ID prefix and route to the
same SQL fallback. Keep the DTO shape identical so no frontend change is needed.
The index endpoint's prefix convention is the source of truth — the detail
endpoint should treat it as a protocol, not a coincidence.

## Why this recurs in jengo projects

The SEO God repo has a document-store-first + SQL-fallback pattern in multiple
places (WordPress content, knowledge sources, URL maps). Every time one of
those pairs gains a new fallback on the index side, the detail endpoint is a
latent empty-popup bug waiting for a user click.

## Preventive check

When adding a fallback to a list endpoint that emits a new ID shape:
1. Grep the controller for a sibling `GET /{id}` handler.
2. If found, apply the same fallback there.
3. If not applied: the feature looks done but is silently broken from click one.

## Instances

- seo-god 869cft5kb (2026-04-18) — this doc's origin case. Fix: PR #452.
