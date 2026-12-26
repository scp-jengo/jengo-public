---
title: jengo-components extraction cluster — source services are coupled to project-specific DbContext, decouple via small injected interfaces
date: 2026-08-25
category: clickup-refinement
status: active
---

## Context

Refining task 703 ("jengo-components: Extract TokenBalanceService to dotnet/billing"), one of
the 14+ sibling tasks in the [[jengo-components-extraction-cluster-hard-predecessor-676]] cluster.
As of this session, `<github-org>/jengo-components` has zero PRs and zero content under `dotnet/`,
`react/`, `node/`, or `scripts/` — only the top-level `COMPONENTS.md` catalog and `README.md`
exist. Task 703 is likely the first sibling to actually land content, so no in-repo precedent
existed to follow beyond the README's own generic "Adding Components" instructions (copy files,
add a README, update COMPONENTS.md).

## The pattern

Every component listed in `COMPONENTS.md` was cataloged directly from its source project with no
decoupling done — the `Source` column just points at the file path inside `seo-god`,
`a client-platform`, `jengo-agi`, etc. Reading `TokenBalanceService.cs` itself confirmed the
service is NOT self-contained: its constructor takes `SEOGodDbContext` (for the two `DbSet`s it
needs) AND a second, unrelated `Hazina.Auth.Identity.Data.ApplicationDbContext` (used only for
one method, `IsUnlimitedAsync`, to check whether the caller has the ADMIN role). Both types are
specific to SEO God's own project structure and its Hazina-based auth stack — copying the file
verbatim into `jengo-components/dotnet/billing/` would not compile in, and would not be usable
by, any other project without first solving this exact coupling.

This is not a TokenBalanceService-specific problem — grep any other `COMPONENTS.md` row and the
`Source` file will very likely reference that project's own `DbContext` type, or a
project-specific auth/identity model, the same way. The next sibling task to be refined or
implemented (any of the `dotnet/*` rows) should expect to hit the identical shape of problem.

## The fix that keeps the component genuinely portable

Rather than leaving "wire this up to your own DbContext" as vague prose in a README, refine (and
implement) each extraction with two small consumer-implemented interfaces:

1. A DbSet-accessor interface exposing only the tables the service actually touches (e.g.
   `ITokenBalanceStore { DbSet<TokenBalance> TokenBalances; DbSet<TokenTransaction>
   TokenTransactions; }`) — the consuming project's own `DbContext` implements it (or a thin
   adapter wraps it), so the extracted service takes the interface in its constructor instead of
   the concrete source-project `DbContext` type.
2. A capability-check interface for whatever cross-cutting concern the original code reached
   into a second, unrelated DbContext for (here: `IAdminBypassChecker { Task<bool>
   IsUnlimitedAsync(string userId); }`) — decoupling this from the concrete auth stack means the
   component doesn't drag a specific auth library's schema along with it.

A minimal class-library `.csproj` referencing only EF Core's abstractions (not the source
project's own persistence package) alongside the copied files lets `dotnet build` prove the
decoupling actually worked — a real, mechanical acceptance check instead of "looks reusable."

## Reuse

When refining or implementing any other `dotnet/*` sibling task in this cluster: read the actual
source file first (not just the COMPONENTS.md one-line description), identify every
project-specific type in its constructor/method signatures, and write the "two small injected
interfaces" pattern into the Done-when instead of leaving genericization as an unstated
assumption. This keeps every extraction to the same bar the task descriptions themselves already
promise ("works with any X project"), rather than a copy-paste that only compiles inside its
original repo.

## Connections

- [[jengo-components-extraction-cluster-hard-predecessor-676]] — repo existence/auth-workaround
  context this doc builds on; that doc's "repo doesn't exist" gap is resolved, this doc addresses
  the next gap (source coupling) that surfaces once implementation actually starts.
