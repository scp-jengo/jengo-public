---
title: EF Core emits UPDATE instead of INSERT for manually keyed children added through a tracked parent's navigation
type: pattern
tags: [ef-core, sqlite, inmemory, dotnet, gotcha]
---

# EF Core: UPDATE-not-INSERT on manually keyed children

## Symptom

A service loads a parent with `Include(c => c.Items)`, creates a child with a manually assigned `Guid` key (`Id = Guid.NewGuid()`), appends it to `parent.Items`, and calls `SaveChangesAsync()`. EF generates an UPDATE for the new child. It matches zero rows.

| Provider | Error |
|---|---|
| InMemory | `DbUpdateConcurrencyException: Attempted to update or delete an entity that does not exist in the store` (misleadingly points at the parent) |
| SQLite | `expected to affect 1 row(s), but actually affected 0 row(s)`; `UPDATE "CartItems" SET ...` visible with `LogTo` |

## Root cause

With the parent `Unchanged`, relationship fixup attaches the new child, and the change tracker picks the state by heuristic: default key (`Guid.Empty`) means Added; a non-default key may mean Modified, on the assumption that you are wiring up an existing row. A manual `Guid.NewGuid()` takes the second branch.

## Fix

Force `Added` explicitly: `_db.CartItems.Add(item)` (preferred; fixup appends it to `cart.Items`) or `_db.Entry(item).State = EntityState.Added`. Do not also call `cart.Items.Add(item)`, which duplicates the entry in the in-memory collection and over-counts sums.

## Detection

InMemory is too forgiving and its message misleading. Use SQLite in-memory for service-level tests (open one connection, `EnsureCreated`, hand options to the test, use a fresh `DbContext` per operation to mirror scoped DI). When debugging add `.LogTo(Console.WriteLine, LogLevel.Information).EnableSensitiveDataLogging()`: the generated SQL shows which entity is in the wrong state. The bug is dormant until someone loads a parent and adds a child in the same context lifetime, so InMemory tests pass while production fails on first use.
