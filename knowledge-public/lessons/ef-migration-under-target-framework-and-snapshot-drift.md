---
title: Generating an EF Core migration under target-framework drift and model-snapshot drift
type: tool
tags: [ef-core, dotnet, migrations, snapshot, multi-repo]
---

# EF migration generation under TFM drift and snapshot drift

## Context

A sibling library moved to a newer target framework (net10.0) while the application stayed on net9.0, and the local machine had only the newer SDK. `dotnet build` then fails with `NU1201` (project not compatible) on the base branch itself, so every PR shows the same red CI. On top of that the committed model snapshot was out of sync with the live entity configuration, because earlier migrations were merged without regenerating it.

## The problem

1. `dotnet ef migrations add` must build the project, which fails on the framework mismatch.
2. Once that is solved, EF diffs the live model against the stale snapshot and treats the drift as unprocessed changes. The generated `Up`/`Down` then contains your new tables plus all the drift, which already exists in the database through earlier migrations. Running it against an existing database fails with `column already exists`.

## Fix, in order

1. Temporarily bump the target framework in the affected `.csproj` files. Do not commit this.
2. Generate the migration with `dotnet ef migrations add <Name> --project <Infrastructure> --startup-project <Api> --context <DbContext>`.
3. Restore the project files with `git checkout HEAD -- <csproj files>`. Do not reverse the edit with a second `sed`: it corrupts line endings. `git checkout` restores the exact bytes.
4. Hand-trim the migration so `Up()` and `Down()` contain only operations in your scope; remove `AddColumn`, `AlterColumn`, `CreateTable`, `CreateIndex` that belong to drift.
5. Leave the regenerated snapshot as EF produced it. It represents the cumulative model state; the drift was already real, just invisible in the file.

## Failure modes

Not trimming makes the migration fail on a production database; committing the framework bump breaks everyone else; reversing the bump with `sed` creates line-ending noise that hides the real diff. If the drift persists across several PRs, file a separate task to align the frameworks and make it a blocker.
