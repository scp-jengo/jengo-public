---
title: Playwright form-field checks silently no-op against a persistent dev-bypass DB across repeated runs
source: JengoWork task 1141 (TaskManager), 2026-09-01
type: pattern
date_integrated: 2026-09-01
tags: [playwright, headless-verification, taskmanager, idempotency, testing]
relevance_to_jengo: adds to the existing "headless verify" pattern library in jengo-system-private/CLAUDE.md — a new failure mode specific to re-running the same verification script against a dev DB that survives between runs
---

# Playwright form-field checks silently no-op against a persistent dev-bypass DB across repeated runs

## Core Claims
1. A dev-bypass SQLite DB (created fresh by `EnsureCreated()` on first `dotnet run`, then left on disk) persists across every subsequent verification run in the same session/worktree — nothing resets it automatically.
2. Playwright's `locator.fill(text)` and `locator.select_option(...)` still dispatch their DOM events even when the target value equals the field's current value, but React's controlled-input `setState` is a no-op when the new value is `Object.is`-equal to the old one — no re-render, so any effect keyed on that state (e.g. a debounce-triggered autosave) never fires.
3. This produces a **false negative that looks exactly like a real bug**: re-running an autosave-verification script a second time against the same DB can report "0 PUT requests fired" for an edit that, on the first run, correctly fired exactly one PUT — because the second run's target string/value happened to already be what the first run had already saved.

## Key Concepts
- **Idempotent test input**: a test script that always asserts the SAME literal value (e.g. `title_input.fill("Autosave test task RENAMED")`) is not idempotent against DB state that its own prior run already wrote.
- **Dev-bypass instance**: this repo's (and several others') pattern of `ASPNETCORE_ENVIRONMENT=Development` + `Auth:DevUser` in `appsettings.Development.json`, auto-signing in a synthetic user via `GET /api/auth/login` — see `TaskManager.Api/Program.cs`. No real login/IAM needed for local Playwright verification.

## Architecture / Mechanism
The dev SQLite DB lives at `{AppContext.BaseDirectory}/taskmanager.db` (or wherever `ConnectionStrings:Default` points), created via `EnsureCreated()`, and is NOT wiped between `dotnet run` invocations. A verification script that seeds one task via `POST /api/items` and then edits fields on it will, on a second run in the same session, find those fields already holding the values the FIRST run wrote — so a hardcoded target value can be a no-op the second time.

## Implications for Jengo
Any headless verification script that (a) targets a persistent local dev DB and (b) may run more than once in a session (debugging a failing assertion, iterating on selectors) must not assume a clean slate. Two concrete fixes, both applied in this session:
1. **Reset the target record via a direct authenticated API call** (`PUT /api/items/{id}` with known baseline field values) at the top of the script, before navigating the browser at all.
2. Where a reset isn't practical, **read the current value first, then explicitly pick something different** (e.g. read the current `<select>`'s `input_value()` before calling `select_option`) rather than hardcoding a literal that might already match.

## Connections to Existing Knowledge
This slots into the large "headless verify" bullet list in `jengo-system-private/CLAUDE.md` (Debugging & Testing → Browser MCP / Playwright) — that list already documents dozens of environment-specific verification gotchas (stale Vite dev-mode artifacts, IPv4-blocked test hosts, CSS specificity false negatives, etc.). This is the same class of gotcha, specific to a locally-run persistent dev DB rather than a remote/live one.

See also `headless-verify-reused-worktree-inherits-prior-round-seeded-fixtures-1140.md` (task 1140, next day) — the positive mirror of this same persistence: a later review round found a prior round's seeded fixtures still sitting in the DB and reused them directly instead of re-seeding.

## Actionable Takeaways
- When writing a Playwright verification script for autosave/debounce behavior (or any test asserting "exactly one write happened"), always reset or use fresh/unique values, never a fixed literal, when the target environment's DB survives between script runs.
- A `0`-count assertion that "should" be `1` is not automatically evidence of a real bug — check whether the asserted literal value already matches the DB's current state from a prior run before concluding the feature is broken.
