---
title: Nested-route IDOR — child id not scoped to the validated parent id
source: JengoWork task 562 (SEO God, PR #674, AI brand visibility monitoring), review session 2026-08-21
type: pattern
date_integrated: 2026-08-21
tags: [code-review, security, idor, authorization, seo-god, dotnet, ef-core]
relevance_to_jengo: Jengo runs the review flow for every ClickUp/JengoWork task in `review` status across every managed repo — this is a concrete, reusable check that closes a real vulnerability class the existing ~53-check review prompt didn't cover yet.
---

# Nested-route IDOR — child id not scoped to the validated parent id

## Core Claims

1. A controller endpoint whose route carries two nested resource ids (a parent id that IS ownership-checked, and a child id one level deeper that is NOT) can look fully authorization-gated on a fast read while actually being a live IDOR.
2. The gate that "looks correct" is the parent-ownership check the controller calls before doing anything — the vulnerability lives one layer below it, in what the service-layer query for the CHILD id actually filters on.
3. This is invisible to every test the PR itself ships, because normal (same-tenant) usage never exercises a mismatched parent/child pair — the bug only manifests when an attacker deliberately supplies a child id belonging to a DIFFERENT parent than the one named in the URL.
4. It is cheap to both detect (grep the service method's query for a WHERE/FindAsync scoped only to the child id) and verify live (a throwaway two-tenant xUnit repro against an in-memory EF provider, no host needed).

## Key Concepts

- **Parent id vs. child id in a nested route**: `/api/x/{parentId}/y/{childId}` — two distinct ids, two distinct authorization questions ("does the caller own parentId" and "does childId actually belong to parentId").
- **Ownership gate that only covers the parent**: `GetOwnedXAsync(parentId)` proves the caller owns SOME parent resource matching parentId — it says nothing about whether childId, taken from the same URL, is actually a child of that specific parent.
- **Bare `FindAsync(childId)`**: EF Core's `DbSet<T>.FindAsync` (or an equivalent `WHERE Id = @childId`) looks up a row by its own primary key only. If the calling code never adds a second predicate tying it back to the validated parent, the lookup silently succeeds for a child belonging to ANY parent, not just the validated one.

## Key Relations

- A correct sibling endpoint in the SAME controller (e.g. one whose service query is `.FirstOrDefaultAsync(x => x.Id == childId && x.ParentId == parentId)`) is not proof the vulnerable endpoint is also safe — each mutating endpoint needs its own scoping, and one broken sibling among several correct ones is the realistic shape of this bug (it isn't usually every endpoint in a controller, just the one where the pattern was copy-pasted incompletely).
- This is a distinct failure mode from the already-documented `API-KEY-BRIDGE-ROLE-NOT-VERIFIED` and `SELF-SERVICE API-KEY MAX-LEVEL NOT CAPPED` checks (jengo-agi review-prompt checks #16 and #29) — those are about authorization LEVEL (role/clearance) being under-checked; this one is about authorization SCOPE (which specific row) being under-checked. Both live in the same "looks gated, isn't" family.

## Architecture / Mechanism

Concretely, on task 562 (a nested DELETE endpoint with a parent id and a child id in the path):

```csharp
[HttpDelete("{parentId}/sets/{setId}/items/{itemId}")]
public async Task<IActionResult> DeleteItem(int parentId, int setId, int itemId)
{
    var set = await GetOwnedSetAsync(parentId, setId); // scoped correctly
    if (set == null) return NotFound(...);

    var removed = await _service.DeleteItemAsync(itemId); // NOT scoped to setId
    ...
}

public async Task<bool> DeleteItemAsync(int itemId)
{
    var item = await _context.Items.FindAsync(itemId); // bare lookup
    if (item == null) return false;
    _context.Items.Remove(item);
    await _context.SaveChangesAsync();
    return true;
}
```

Anyone who owns a parent and a set of their own passes the ownership check for THEIR OWN ids, then supplies an arbitrary child id belonging to someone else's set in the same URL. The service deletes it with no cross-check. The sibling endpoints in the same controller got this right by folding both ids into one query (`x.Id == childId && x.ParentId == parentId`); the delete was the one place a bare `FindAsync(childId)` slipped through. The finding was raised in review and the fix is the scoped query.

## Implications for Jengo

- Added as the fifty-fourth numbered CHECK in `jengo-agi/Services/AgentCoordinator.cs`'s `BuildReviewTaskPrompt` (`CHILD-ID-NOT-SCOPED-TO-VALIDATED-PARENT CHECK`), commit `55a9a3e`. Every future review-flow dispatch across every managed repo now carries this check.
- The detection heuristic generalizes past .NET/EF Core: any framework where a nested route exposes two ids and the ORM/query layer allows a bare primary-key lookup (Rails `find`, Django `get(pk=...)`, raw SQL `WHERE id = ?`) is susceptible to the identical shape of bug.
- Verification pattern worth reusing: a throwaway xUnit test file added temporarily to the SAME test project (in-memory EF provider, two seeded tenants), run once to confirm exploitability, then deleted before the final review comment — this is materially cheaper than standing up a live host and gives a definitive yes/no instead of a code-reading guess. Same "verify live, delete before shipping" discipline already established for the security-review checks in this file (API-KEY-BRIDGE-ROLE-NOT-VERIFIED, SELF-SERVICE-API-KEY-MAXLEVEL).

## Connections to Existing Knowledge

- `jengo-knowledge-private/knowledge/review-api-key-bridge-role-not-verified-869ebn59q.md` — same "gate looks right, checks the wrong thing" family, different axis (role vs. scope).
- `jengo-knowledge-private/knowledge/review-self-issued-api-key-maxlevel-not-capped-869eed821.md` — same family, clearance-level axis.
- `jengo-knowledge-private/knowledge/seo-god-outcome-tracking-idempotent-ingestion-pattern-551.md` — same PR/task-cluster's sibling task (551, outcome dashboard), reviewed the same session; the merge conflict between task 551's and 562's branches (both touching `SEOGodDbContext.cs`/migrations) resolved cleanly with no stowaway-duplicate table names — worth cross-checking if a future review on either task references this one.

## Actionable Takeaways

- When reviewing any nested-route mutating endpoint (DELETE/PUT/PATCH with 2+ ids in the path), explicitly trace the service-layer query for EVERY id in the path, not just confirm a controller-level "ownership check" method was called before it.
- Prefer to write the live throwaway repro even when the code read looks conclusive — it took under two minutes here and turned a plausible reading into a confirmed, unambiguous finding worth blocking a merge on.
