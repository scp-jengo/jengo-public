# Self-service scoped API keys: same-name reuse shares an identity, leaking board access via the binary access check

Task 3915 (taskmanager, PR #150) opened `ApiKeysController.Create` to non-admins:
any authenticated user can mint a `tm_` key scoped to one board at one level
(`ScopeBoardId`/`ScopeLevel`, task 1575's data model). Round 1 review caught and
fixed a real bug (a self-service key colliding its name with a pre-existing
agent identity inherited that identity's full board access). Round 2 found a
**sibling variant of the same root cause that the round-1 fix does not close**.

## The gap

`Create`'s agent-identity resolution (`ApiKeysController.cs`) keys the
underlying `User` row on `"agent:" + name + ":self:" + creatorUserId` for a
non-admin caller. This correctly stops two DIFFERENT users from colliding.
It does nothing to stop the SAME user from minting two scoped keys with the
SAME name pointed at DIFFERENT boards — a very plausible default (`"mcp"`,
`"integration"`, `"claude"`). Both keys resolve to one shared agent `User`,
and `Create`'s (pre-existing, task-1575) `BoardAccess`-row-granting logic adds
one row per creation call to that SAME shared user — so the shared identity
accumulates a `BoardAccess` grant per board across every same-named key.

The reason this matters: `BoardAccessExtensions.HasBoardLevelAsync` (the
level-aware check) DOES consult `KeyScopeBoardId`/`KeyScopeLevel` first and
confines a scoped key to exactly its own board. But
`HasBoardAccessAsync`/`AccessibleBoardIds` — the plain BINARY visibility
check used by ~40+ call sites across `BoardsController` (List/Get),
`WorkItemsController`, `ClickUpV2Controller` (the compatibility layer this
task's own notes name as the future MCP/ChatGPT surface), `AttachmentsController`,
`GitHubController`, `RepoWatchesController`, `SwimlaneTemplatesController`,
`TaskChatController`, `FoldersController`, `AnalyticsController` — never looks
at `KeyScopeBoardId` at all. It just asks "does this User have ANY
`BoardAccess` row for this board", which is now true for every board any
same-named key of theirs was ever scoped to.

Live-reproduced with a throwaway xUnit test (added, run, reverted — not
committed): human has Full on board A, Read on board B; mints scoped key
`"shared-key-name"` → A/Full, then ANOTHER scoped key, same name, → B/Read.
Authenticating as key 2 (scoped only to B): `GET /api/boards/{A.Id}` → 200 OK
(expected 404), and board A appears in key 2's own `GET /api/boards` list.

## Why this wasn't a bug before this task

Under the admin-only regime (task 1575), only a fully-trusted admin could
create scoped keys and reuse a name — harmless, since an admin already has
full access to everything anyway. Task 3915 makes the SAME mechanism
reachable by non-admins minting their own keys for THIRD PARTIES (the task's
own stated purpose: hand a narrow credential to a teammate/tenant/MCP client).
Two of a user's own same-named-but-differently-scoped keys, handed to two
different less-trusted integrations, now cross-leak between those
integrations — not a privilege escalation past the *creator's* own ceiling,
but a real defeat of the entire point of per-key scoping.

## Pattern to check for next time

Whenever a scoped-credential system layers a NARROW per-credential
restriction (here: `KeyScopeBoardId`) on top of a WIDER per-identity grant
table (here: `BoardAccess` rows on the underlying `User`), and identity reuse
across credentials is possible (same name, same creator), audit EVERY access
check the credential's requests flow through — not just the one check that
was built alongside the narrow restriction. A codebase can have two
parallel access-check functions (one scope-aware, one not) serving what look
like the same purpose; grep for every caller of the NOT-scope-aware one once
you know the scope-aware one exists, the same shape as the
PARALLEL-IMPLEMENTATION-PATH-UNGATED and CHILD-ID-NOT-SCOPED-TO-VALIDATED-PARENT
checks in the review protocol, but the trigger here is identity SHARING
across nominally-independent credentials rather than a second implementation
or a missing id filter.

## Fix implemented (PR #150, commit 36cb056, 2026-09-23)

Made `HasBoardAccessAsync`/`AccessibleBoardIds` scope-aware the same way
`HasBoardLevelAsync` already is, exactly as suggested above: check
`KeyScopeBoardId`/`KeyScopeLevel` first (straight off the CURRENT request's
authenticating key) and confine to that one board before ever falling through
to the raw `BoardAccesses` lookup. Both methods now take `HttpContext`
directly instead of the exploded `(userId, isAdmin, isCustomer, tenantId)`
params — a signature change forces every caller through the scope-aware path,
rather than leaving the old unsafe overload available for a future call site
to accidentally pick. Updated all 11 controllers / ~50 call sites (mechanical
sed-style replace: `(UserId, id, IsAdmin, IsCustomer, TenantId)` →
`(HttpContext, id)`).

Regression test added reproducing this doc's own live proof verbatim (Full on
board A via key 1, Read-only board B via key 2 sharing key 1's name — key 2
must never see board A): `ScopedApiKeysTests.
NonAdminHuman_sameNamedScopedKeys_neverLeakBoardVisibilityIntoEachOther`.
Confirmed it fails on the pre-fix commit and passes on the fix commit.
Full suite: 361/362 — the 1 failure is `AttachmentsApiTests.
Upload_withoutConfiguredRoot_fallsBackToAppDataUploads`, a pre-existing
shared-directory race against `BoardsApiTests` under full-suite parallel
execution; confirmed unrelated (passes in isolation, and passed 357/357 on
the pre-round-2 commit too).

See also [[api-key-bridge-role-not-verified]], [[child-id-not-scoped-to-parent-idor]].
