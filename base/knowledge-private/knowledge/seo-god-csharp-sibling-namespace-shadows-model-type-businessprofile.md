---
title: SEOGod.Services.BusinessProfile namespace shadows SEOGod.Core.Models.BusinessProfile type
source: task 1557 (SEO God, JengoWork board 5)
type: discovery
date_integrated: 2026-09-05
tags: [seo-god, csharp, namespace-collision, compiler-gotcha, business-profile]
relevance_to_jengo: recurring, silent-until-build compiler trap specific to the seo-god codebase's own namespace layout — costs a real build/fix cycle every time it's hit fresh
---

# SEOGod.Services.BusinessProfile namespace shadows the BusinessProfile model type

## Core Claims

1. `seo-god`'s backend has a namespace `SEOGod.Services.BusinessProfile` (housing
   `BusinessProfileDetectionService` and friends) that sits as a sibling of the domain model
   class `SEOGod.Core.Models.BusinessProfile`.
2. Any `.cs` file under `SEOGod.Services.*` (not just `SEOGod.Services.BusinessProfile` itself)
   that does `using SEOGod.Core.Models;` and then references `BusinessProfile` unqualified as a
   TYPE fails to compile with `error CS0118: 'BusinessProfile' is a namespace but is used like a
   type` — the compiler resolves the bare identifier to the sibling NAMESPACE, not the `using`-ed
   type, because C# unqualified-name lookup checks nested namespaces of the enclosing namespace
   chain (here, anything nested directly under `SEOGod.Services`) before honoring an unrelated
   `using` directive's type.
3. This is invisible until `dotnet build` — nothing in the IDE/editor for a quick grep-and-edit
   flags it, and the error message itself ("is a namespace but is used like a type") reads as
   generic enough that a first-time hit doesn't obviously point at the fix.
4. `BusinessProfileController.cs` already worked around this with a type alias:
   `using BusinessProfileEntity = SEOGod.Core.Models.BusinessProfile;` — but that fix lives ONLY
   in that one file; every other new file under `SEOGod.Services.*` that needs the model type
   hits the same wall fresh, with no compiler hint pointing back at the existing precedent.

## Key Concepts

- **Sibling-namespace shadowing:** when a namespace and a `using`-imported type share an
  unqualified name and both are reachable from the current scope, C#'s namespace-first lookup
  order (walk the enclosing namespace chain outward, THEN consult `using` directives) means the
  namespace wins, not the type.

## Architecture / Mechanism

File `SchemaMarkupService.cs` lives in `namespace SEOGod.Services.AI;`. `SEOGod.Services.AI` is
nested inside `SEOGod.Services`. `SEOGod.Services.BusinessProfile` is ALSO nested directly inside
`SEOGod.Services` — a sibling of `SEOGod.Services.AI`. Because `SEOGod.Services` is an enclosing
namespace of the file's own namespace, its immediate children (including the
`SEOGod.Services.BusinessProfile` namespace) are in scope for unqualified lookup ahead of any
`using`-imported type from a completely different namespace tree
(`SEOGod.Core.Models.BusinessProfile`).

## Implications for Jengo

- Any future SEO God task that needs to reference the `BusinessProfile` domain model type from a
  file under `SEOGod.Services.*` (which is most of the AI/generation service layer) should
  immediately reach for the same alias BusinessProfileController.cs already uses:
  `using BusinessProfileEntity = SEOGod.Core.Models.BusinessProfile;`
  — don't spend a build-fail cycle rediscovering the CS0118 diagnosis from scratch.
- General pattern worth watching for in ANY C# codebase, not just this one: before naming a new
  service-layer namespace after a domain model (e.g. `Services.Foo` next to a `Models.Foo` type),
  check whether any sibling file under the enclosing namespace will ever need to reference the
  model type unqualified — if so, either alias it up front or pick a namespace name that doesn't
  collide with the model's own simple name.

## Connections to Existing Knowledge

- [[seo-god-ef-migrations-add-requires-explicit-context-flag]] — same session used the
  `--context SEOGodDbContext` flag this doc covers, confirming it's still required as of
  2026-09-05.
- [[seo-god-github-cli-tokens-revoked-pr-creation-blocked]] — same session used vault entry to push/open PR #850 against `owner/seo-god`, confirming the workaround
  is still the correct path as of 2026-09-05 (`git push` via SSH remote, `gh pr create` via the
  inline `GH_TOKEN`).

## Actionable Takeaways

- Grep for `using BusinessProfileEntity = SEOGod.Core.Models.BusinessProfile;` in any new
  `SEOGod.Services.*` file that needs the domain model type — copy the alias instead of
  rediscovering the compiler error.
- More generally: a `CS0118 '<X>' is a namespace but is used like a type` error in this codebase
  (or any codebase with a `Services.<ModelName>` namespace next to a `Models.<ModelName>` class)
  is a naming-collision diagnosis, not a missing-`using` diagnosis — the fix is an alias or a
  fully-qualified reference, not adding another `using` line.
