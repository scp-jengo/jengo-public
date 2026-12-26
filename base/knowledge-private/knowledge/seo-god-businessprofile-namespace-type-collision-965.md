---
title: seo-god's SEOGod.Services.BusinessProfile namespace shadows the BusinessProfile type
source: task 965 (SEO God, Entity sameAs / Social Profile Schema Checker), PR #768
type: discovery
date_integrated: 2026-08-30
tags: [seo-god, csharp, namespace-resolution, compile-error, audit-checkers]
relevance_to_jengo: recurring codebase-specific C# gotcha that silently breaks the next feature/session touching AuditContext or any other type nested under SEOGod.Services.Audit that needs to reference the BusinessProfile model type
---

# seo-god's `SEOGod.Services.BusinessProfile` namespace shadows the `BusinessProfile` type

## Core Claims
1. `backend/SEOGod.Services/BusinessProfile/BusinessProfileDetectionService.cs` declares `namespace SEOGod.Services.BusinessProfile;` — a namespace with the exact same name as the domain model `SEOGod.Core.Models.BusinessProfile`.
2. Any file inside `SEOGod.Services.Audit` (or any other namespace nested under `SEOGod.Services`) that writes the unqualified identifier `BusinessProfile` as a type gets `CS0118: 'BusinessProfile' is a namespace but is used like a type` — even with `using SEOGod.Core.Models;` present.
3. Root cause: C# resolves an unqualified name by searching the current namespace, then each enclosing namespace (outward) for a matching namespace-member (type OR nested namespace) BEFORE consulting `using` directives in scope. `SEOGod.Services.Audit` is nested inside `SEOGod.Services`, so the sibling namespace `SEOGod.Services.BusinessProfile` is visible unqualified from anywhere under `SEOGod.Services`, and wins over the `using`-imported type.
4. This is invisible until you actually add a `BusinessProfile`-typed member somewhere under `SEOGod.Services` — the codebase had gone since 2026-07-11 (when BusinessProfile was introduced) without anyone declaring a `BusinessProfile`-typed property/parameter/local inside `SEOGod.Services.Audit` specifically, until task 965 added `AuditContext.BusinessProfile`.

## Key Concepts
- **Namespace-member lookup vs. using-directive lookup**: two distinct phases of C# unqualified-name binding, with namespace-member lookup taking priority in enclosing scopes.
- **Feature-named service namespace == domain model type name**: a naming convention risk — `SEOGod.Services.<Feature>` namespaces in this codebase are named after the feature/entity they serve (BusinessProfile, Testimonials, WordPress, Audit, AI...), and several of those names ARE ALSO `SEOGod.Core.Models` type names.

## Architecture / Mechanism
Confirmed collision chain for task 965:
```
namespace SEOGod.Services.BusinessProfile;              // BusinessProfileDetectionService.cs
public class BusinessProfileDetectionService { ... }

namespace SEOGod.Services.Audit;                         // AuditModels.cs
using SEOGod.Core.Models;                                 // brings in the TYPE SEOGod.Core.Models.BusinessProfile
public class AuditContext
{
    public BusinessProfile? BusinessProfile { get; init; } // CS0118 — binds to the SIBLING NAMESPACE, not the type
}
```
Fix: fully qualify the type at the declaration site — `public SEOGod.Core.Models.BusinessProfile? BusinessProfile { get; init; }`. A `using` alias (`using BusinessProfile = SEOGod.Core.Models.BusinessProfile;`) does NOT help here since the alias name itself would collide the same way at the point of use inside that namespace scope — full qualification of the type (not necessarily the property name) is the reliable fix.

## Implications for Jengo
- Before adding any type reference inside `SEOGod.Services.Audit` (or generally: before declaring an unqualified type name that matches an existing `SEOGod.Services.<X>` namespace in this repo — known collision-prone names so far: `BusinessProfile`), check whether a sibling namespace under `SEOGod.Services` already claims that exact name. `grep -rn "^namespace SEOGod.Services\." backend/SEOGod.Services/ | sort -u -t. -k4` lists every existing `SEOGod.Services.*` namespace name to cross-check against.
- If `dotnet build` reports `CS0118: '<X>' is a namespace but is used like a type` on a name you expected to resolve to a `SEOGod.Core.Models` type, this exact collision is almost certainly the cause — fully qualify the type rather than debugging `using` directives.

## Connections to Existing Knowledge
- Extends the general "verify before trusting a codebase convention" discipline this session also demonstrated (used the Explore agent + direct git archaeology to confirm PR #760 was a hardcoded marketing-site fix, not a reusable per-client feature, before building on top of the wrong assumption).

## Actionable Takeaways
- When extending `AuditContext` (or any `SEOGod.Services.Audit.*` type) with a new domain-model-typed field in the future, default to fully-qualifying the type name if its short name matches any `SEOGod.Services.*` namespace.
