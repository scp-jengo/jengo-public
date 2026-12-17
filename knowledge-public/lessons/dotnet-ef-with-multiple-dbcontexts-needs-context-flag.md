---
title: `dotnet ef migrations add` fails without `--context` when a project references two DbContexts
type: lesson
tags: [engineering, review, process]
---

# `dotnet ef migrations add` fails without `--context` when a project references two DbContexts

A backend wired in two `DbContext` types: its own and one pulled in transitively from an identity library. `dotnet ef migrations add` then fails with only "More than one DbContext was found. Specify which one to use", without naming them, which makes it look like something is broken.

Fix: pass `--context <Full.Namespace.AppDbContext>` together with `--project` and `--startup-project`. If unsure of the name, `dotnet ef dbcontext list` prints both discovered contexts.

Related habits: when a repo has no solution file, build and test each project by its `.csproj` path; and when a repo has two separate test projects, run both for any change.
