---
title: Sibling-save-path pattern also hits REST-vs-Admin-form pairs, not just two frontend JS callers
source: task 869enmewd, PR #34 (owner/simple-translation-manager)
type: pattern
date_integrated: 2026-08-22
tags: [code-review, sibling-save-path, wordpress, rest-api, unique-constraint]
relevance_to_jengo: narrows a review checklist item that had previously only been confirmed with frontend-JS-to-frontend-JS sibling pairs
---

# Sibling-save-path variant: REST endpoint vs admin-post.php form handler

## Core Claim

The already-documented SIBLING-SAVE-PATH-SHARES-UNFIXED-BUG check (see
`knowledge/review-sibling-save-path-shares-unfixed-bug-869eed1d8.md`) was previously confirmed
only between two frontend JS callers hitting the same backend endpoint. This task confirms the
same failure shape between two *backend* handlers that independently write the same DB table for
conceptually the same action, reached through entirely different transport layers.

## What Happened

Task 869enmewd fixed `Admin::add_language()` (WordPress admin-post.php form handler, nonce-gated)
in `includes/class-admin.php`: adding a language code that already exists (inactive) now
reactivates the row instead of hitting the `code` column's UNIQUE KEY and failing with a generic
`db_error`.

`ApiController::create_language()` in `includes/class-api.php` — the plugin's REST `POST
/languages` route — has the **identical unguarded `$wpdb->insert()`** with zero pre-check for an
existing row. Calling it for a code that already exists (active or inactive) throws the same
`Exception('Database operation failed')` and returns a generic `db_error` WP_Error, with no
reactivate path and no specific "already active" message.

## Why This Wasn't Flagged as Blocking

Grepped every `.js` file in `assets/` for a call to this REST route — zero hits. The admin UI's
"Add Language" button submits via `admin-post.php` (nonce + `check_admin_referer`), not the REST
API. The REST route is presumably for external consumers (WP-CLI, another site, an integration)
that this task's own acceptance criteria (all scoped to "the STM Languages admin screen") never
named. Proportionality call: same shape as ORTHOGONAL-DEFERRED-DECISION/MODULAR-CHECKER-SHARED-
FIELD-UNCONSUMED — approve and merge the well-scoped, fully-tested fix, name the sibling gap as a
non-blocking follow-up in the merge comment rather than block or silently ignore it.

## Implications for Jengo

When running the SIBLING-SAVE-PATH-SHARES-UNFIXED-BUG check, don't limit the sibling search to
"other frontend files calling the same endpoint path." Also grep the backend for other
handlers/routes writing the *same table* for the *same conceptual action* through a *different*
transport (REST route vs form-post handler vs WP-CLI command vs admin-ajax handler) — these drift
independently exactly like duplicated frontend save-gate logic does, since each was written at a
different time by a different author reasoning about a different entry point.

## Connections to Existing Knowledge

- `knowledge/review-sibling-save-path-shares-unfixed-bug-869eed1d8.md` — the frontend-JS variant
  this generalizes
- `knowledge/review-new-state-exposes-latent-untouched-code-path.md` — same plugin
  (simple-translation-manager), a different prior confirmed gap (inactive-language content
  reachable via `?lang=` with no active-status check)
