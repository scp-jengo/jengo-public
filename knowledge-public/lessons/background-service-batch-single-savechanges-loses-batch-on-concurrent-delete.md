---
title: A BackgroundService batch tick with one trailing SaveChangesAsync loses the whole batch on a concurrent delete
type: pattern
tags: [dotnet, efcore, concurrency, background-service, idempotency]
---

# Batch tick plus a single SaveChanges is not safe against concurrent deletes

## Pattern

A tick loop that processes N due items (each with a real side effect such as an SMTP send) and calls `SaveChangesAsync()` once after the loop is vulnerable. If a concurrent request deletes one of those rows mid-tick (for example an "undo" endpoint using `ExecuteDeleteAsync`), EF Core's row-count check makes the final `UPDATE` for that row affect 0 rows and throw `DbUpdateConcurrencyException`. This is EF's baseline behavior, with no explicit concurrency token needed.

The exception aborts the entire batch's save. Every other item that already had its side effect never gets its "done" status persisted. If the outer catch only logs, the next tick re-queries the "still pending" rows and repeats the side effect: a real duplicate send.

## Detection

Look for a tick service that (1) loads multiple due rows into one batch, (2) performs a per-item external side effect in a loop, and (3) has exactly one `SaveChangesAsync()` after the loop. Then check whether any endpoint can delete or invalidate those rows concurrently (undo, cancel, retract).

## Verification

A throwaway console app with two `DbContext` instances on the same SQLite file reproduces it in a minute: context A loads and tracks a row, context B runs `ExecuteDeleteAsync`, then A's `SaveChangesAsync()` throws live.

## Fix

Claim each item atomically before the side effect (`ExecuteUpdateAsync` flipping `queued` to `sending` with a `WHERE Status == "queued"` filter, proceed only if one row was affected). Skip on a lost claim. Persist each item's outcome with its own save so one conflict cannot block the rest.
