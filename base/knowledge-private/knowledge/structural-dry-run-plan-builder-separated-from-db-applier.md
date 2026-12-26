---
title: Making --dry-run provably zero-write by never constructing a DbContext on that path
source: JengoWork task 5 (taskmanager repo, TaskManager.Import — ClickUp board importer, PR #2)
type: pattern
date_integrated: 2026-08-12
tags: [dry-run, architecture, import-export, code-review, dotnet, ef-core]
relevance_to_jengo: reusable design for any future "import/export/migrate X with a --dry-run flag" task, and a concrete answer to review instructions like "confirm dry-run makes no writes (check the code, not just behavior)"
---

# Making --dry-run provably zero-write by never constructing a DbContext on that path

## Core Claims

1. The common way to implement `--dry-run` is to thread a `bool dryRun` flag down into the write
   logic and wrap every mutating call in `if (!dryRun) { ... }`. This works, but a reviewer can
   never be fully sure every write site got the guard — the safety property is scattered across
   the codebase and must be re-verified line by line on every change.
2. A structurally stronger design: split the tool into a **plan builder** (reads only, from the
   external source — an API, a file, another DB — never touches the *target* datastore) and a
   **plan applier** (reads the already-built, fully in-memory plan and writes it). `--dry-run`
   calls the builder and prints the result; it is never given a reference to a `DbContext`/
   connection at all. `--dry-run`-ness stops being a flag checked at write time and becomes a
   branch in `Program.cs` that simply never reaches the code capable of writing.
3. This is strictly easier to review: "does dry-run write anything" reduces to "is
   `PlanApplier`/`AppDbContext` referenced anywhere on the dry-run branch of `Program.cs`" — a
   single grep, not an audit of every mutating call site.
4. Applies beyond dry-run flags: any task whose review explicitly asks to confirm a safety
   property "in the code, not just behavior" is a signal to reach for a structural proof (a type
   that literally cannot do the unsafe thing) over a runtime check, wherever the two are equally
   cheap to build.

## Architecture / Mechanism

```
Program.cs
  ├─ dry-run:  ClickUpClient → PlanBuilder.BuildAsync() → print plan → exit
  │             (PlanBuilder.cs has ZERO references to AppDbContext/EF Core)
  └─ real run: ClickUpClient → PlanBuilder.BuildAsync() → PlanApplier.ApplyAsync(db, plan)
                (only this branch ever constructs a DbContextOptionsBuilder)
```

`ImportPlan`/`PlanLane`/`PlanTask`/`PlanComment` are plain in-memory records with no persistence
awareness at all — the same plan object literally can't tell whether it's about to be printed or
written, which is what makes the two code paths trustworthy independently.

Idempotency on the real-run side used the codebase's own existing convention rather than
inventing a new one: three new nullable "source id" tracking columns (`Board.ClickUpListId`,
`WorkItem.ClickUpTaskId`, `TaskComment.ClickUpCommentId`), self-healed into the existing
guarded-`ALTER TABLE` startup block the same way every other post-launch column in this repo was
added (`Program.cs`, see `docs`/`README.md`'s "Database schema convention" section) — no EF
migrations exist in this project, so any new column must follow that pattern or it silently never
exists on a database that predates the change.

## Implications for Jengo

- Before implementing any `--dry-run`/`--plan`/`--what-if` flag, default to the split-builder
  design above rather than an `if (!dryRun)` scatter, especially when the task's own review
  instructions explicitly ask for a code-level (not just behavioral) guarantee.
- When a task says "reuse `X.PrivateHelper()`", the cheapest form of reuse across a project
  boundary (e.g. a new console project referencing an existing ASP.NET Core project) is often
  just widening that one method's visibility to `public static` — no `InternalsVisibleTo`,
  no duplicated logic, and the reviewer can grep the call site directly to confirm real reuse
  happened instead of an independent reimplementation that merely behaves the same today.
- When a new import/sync tool needs idempotency and the target has no ORM-migration tooling, add
  narrow nullable "source id" tracking columns to the existing entities rather than inventing a
  side-table or encoding the source id into a free-text field — it composes cleanly with an
  existing guarded-ALTER self-heal convention and is a single indexed equality check per entity.

## Connections to Existing Knowledge

- `headless-verify-internal-startup-migration-via-projectreference-console-harness.md` — same
  "console project with a `<ProjectReference>` to a Web SDK project, no hosting required" trick,
  used there for verification and here for the shipped feature itself.
- `github-multi-account-workflow.md` (2026-08-12 GCM section) — hit and resolved via the
  documented `-c credential.helper=` override on this exact task/repo (taskmanager,
  `<github-org>` org), confirming that fix works from a freshly `git worktree add`-ed worktree too.

## Actionable Takeaways

- "Confirm X makes no writes — check the code, not just behavior" in a task's review section is a
  direct hint to make the safety property structural (a code path with no capability to write),
  not just a passing runtime test.
- `dotnet run --project Foo` against a bare console `.csproj` with one `<ProjectReference>` needs
  no `.sln` — useful for small utilities/harnesses that don't belong bundled into an existing
  Web SDK project.
