---
title: TaskManager BoardsController.Swimlanes left on the old 3-arg access check, locking real customers out of their own board
source: JengoWork task 460 (TaskManager multi-tenant workspaces), PR #40, review round, 2026-09-03
type: discovery
date_integrated: 2026-09-03
tags: [taskmanager, authorization, multi-tenant, partial-migration, code-review, jengowork]
relevance_to_jengo: taskmanager is one of Jengo's own primary boards (JengoWork board 3) — same PR, same file family as taskmanager-api-key-transport-implies-admin-breaks-restricted-role-460.md; this is the SECOND distinct authorization gap found in the same PR, confirming a controller-wide partial-adoption pattern is a live risk class here, not a one-off.
---

# TaskManager BoardsController.Swimlanes left on the old 3-arg access check

## Core Claims
1. `BoardAccessExtensions.HasBoardAccessAsync`/`AccessibleBoardIds` grew two new optional trailing parameters (`isCustomer = false`, `tenantId = null`) to support tenant-scoped customer access. Any call site that keeps calling the OLD 2/3-arg overload silently defaults `isCustomer` to `false` — for a real customer actor (not admin, no `BoardAccess` grant rows exist for customers by design), that always evaluates to `NotFound`, even on their OWN tenant's board.
2. Of the ~12 call sites in `BoardsController.cs`, only `List()` and the newly-added `Get(id)` were updated to pass `IsCustomer`/`TenantId`. `Update`, `Delete`, `Access`/`GrantAccess`/`RevokeAccess`, and — critically — the READ-ONLY `Swimlanes(id)` GET endpoint were all left on the old signature.
3. This is invisible to the PR's own test suite (`MultiTenantApiTests.cs`, 8 tests, all passing) because every test that needs a board's swimlanes fetches them with the ADMIN client (`LaneByNameAsync(admin, boardId, "todo")`) for setup purposes — no test ever calls `GET /api/boards/{id}/swimlanes` as the customer actor itself.
4. Confirmed live with a throwaway xUnit test added directly to the PR branch: a customer correctly gets 200 from `GET /api/boards/{id}` (the one endpoint that WAS fixed) but 404 from `GET /api/boards/{id}/swimlanes` for the exact same board they're assigned to. Without swimlane data the frontend cannot render the board's Kanban structure at all — this breaks the customer's ability to view their own workspace, which is the task's own core acceptance criterion, not an edge case.

## Key Concepts
- **Partial adoption of a default-parameter signature change.** Adding new optional trailing parameters to a shared helper is a classic "safe, additive, backward-compatible" refactor from a compile-time point of view — every existing call site still compiles with zero changes. That same property is exactly what makes it dangerous: nothing forces (or even flags) the other call sites in the same file/class to be revisited, so a change that needs to reach 12 call sites can land having actually reached 2, with a clean build and passing tests the whole time.
- **Read vs. write call sites need different scrutiny.** The write-oriented gaps left in this PR (Update/Delete/Access management, swimlane CRUD) are plausibly intentional — a customer arguably shouldn't be able to rename/delete a board or manage grants, and `CreateBoard_isForbiddenForCustomer` shows deliberate write restriction is part of the design. But `Swimlanes(id)` is a pure GET, structurally identical in purpose to `Get(id)` (which WAS fixed) and to WorkItemsController's fully-updated read endpoints — there's no plausible "customers shouldn't see this" argument for it, which is what makes it a bug rather than a design choice.

## Architecture / Mechanism
```csharp
// BoardAccessExtensions.cs — the shared choke point, correctly updated:
public static Task<bool> HasBoardAccessAsync(this AppDbContext db, int userId, int boardId,
    bool isAdmin = false, bool isCustomer = false, int? tenantId = null)
{
    if (isCustomer)
        return tenantId == null ? Task.FromResult(false)
            : db.Boards.AnyAsync(b => b.Id == boardId && b.TenantId == tenantId);
    return isAdmin ? Task.FromResult(true) : db.BoardAccesses.AnyAsync(a => a.BoardId == boardId && a.UserId == userId);
}

// BoardsController.cs:245-251 — NOT updated, still the pre-migration call shape:
[HttpGet("{id:int}/swimlanes")]
public async Task<IActionResult> Swimlanes(int id)
{
    if (!await _db.HasBoardAccessAsync(UserId, id, IsAdmin)) return NotFound();   // isCustomer defaults false
    ...
}

// vs. BoardsController.cs:370-377 — the ONE endpoint that got the fix:
if (IsCustomer)
{
    var isTenantBoard = TenantId != null && await _db.Boards.AnyAsync(b => b.Id == id && b.TenantId == TenantId);
    if (!isTenantBoard) return Forbid();
}
else if (!await _db.HasBoardAccessAsync(UserId, id, IsAdmin)) { return NotFound(); }
```
Cross-controller check during review found `WorkItemsController.cs` fully and consistently updated (every one of its ~11 `HasBoardAccessAsync` calls passes `IsCustomer, TenantId`), while `AttachmentsController.cs`'s one call site was also correctly updated — so the migration was NOT abandoned wholesale, it was specifically incomplete within `BoardsController.cs` itself, plus entirely untouched in ~8 OTHER controllers in the same codebase — all of which fail CLOSED (404/empty list) for a customer's API key, a lower-severity but real completeness gap noted as a non-blocking follow-up rather than a CHANGES REQUESTED item, since none of them are on the customer's core "view my board" path and none leak data (every direction confirmed fail-closed, never fail-open).

## Implications for Jengo
- When reviewing ANY PR that adds new optional/default parameters to a shared access-check helper specifically to support a NEW actor class, grep every call site of that helper across the WHOLE codebase (not just the files the PR's own diff touches) and classify each: read vs. write, and whether the new actor class should plausibly reach it. Do not accept "the PR's own tests pass" as proof of complete coverage when the new actor class's own test helper is only used from the "customer acts" side — check whether OTHER helper functions in the same test file quietly use an ADMIN client for setup work on a resource the new actor should also be able to read.
- The cheap, decisive verification here was a throwaway xUnit test (added, run, observed the live 404, then fully reverted before finishing review) rather than static reasoning alone — the shared extension method's default-parameter fallthrough is easy to state confidently from reading the code, but running it against the actual DbContext/test factory confirmed there wasn't some other implicit BoardAccess-grant path (e.g. auto-granting customers a BoardAccess row somewhere in `TenantsController.ProvisionCustomer`) that would have made the static read wrong.

## Connections to Existing Knowledge
- `taskmanager-api-key-transport-implies-admin-breaks-restricted-role-460.md` — same PR (#40), same session's earlier finding (the `IsAdmin`/`IsCustomer` transport-implies-admin bug), already fixed by the time this review ran. That fix's own doc comment on `IsAdmin` explicitly reasoned through the new customer actor class for THAT ONE primitive; this finding shows the same "new actor class needs every existing call site re-audited" discipline didn't fully propagate to the DOWNSTREAM helper (`HasBoardAccessAsync`) it enabled — a caution that fixing the root authorization primitive is necessary but not sufficient when many call sites consume it with their own default arguments.
- General pattern family: this is the taskmanager-specific confirmed instance of the "PARALLEL-IMPLEMENTATION-PATH-UNGATED" / "SIBLING-SAVE-PATH-SHARES-UNFIXED-BUG" class already documented repeatedly for a client-platform and seo-god (see the jengo-agi review-protocol prompt's own extensive catalog of these) — same shape, new codebase: a security/access-model change correctly reaches SOME call sites of a shared function and not others in the same file, invisible to tests because the new actor's own test helper never exercises the missed site.

## Actionable Takeaways
- When reviewing a TaskManager (or any codebase) PR that changes a shared authorization helper's signature to add a parameter for a new actor class: `grep -rn "<helperName>(" --include=*.cs` across the ENTIRE repo, not just the PR's touched files, and check each call site individually against the new parameter — a clean build proves nothing here since the new parameters are optional/defaulted.
- For any customer/restricted-role addition to a Kanban-style board app specifically: the minimum "can view their own board" surface is board metadata (`Get`) + swimlanes/lanes (`Swimlanes`) + items (`List`/items endpoints) — verify all three are wired for the new role, not just the board and item endpoints, since swimlanes/lanes are easy to overlook as "just configuration" when they're actually required to render the board at all.
