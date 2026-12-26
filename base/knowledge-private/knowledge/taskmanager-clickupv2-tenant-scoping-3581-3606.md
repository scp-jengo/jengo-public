---
name: taskmanager-clickupv2-tenant-scoping-3581-3606
description: taskmanager ProvisioningController.cs (task 3581) repeats the exact false "ClickUpV2Controller already enforces tenant scoping" claim that task 3580's review already flagged as wrong -- a doc-comment authorization claim survived one full task cycle uncorrected
metadata:
  type: project
---

Confirmed 2026-09-18, task 3606 refinement. [[taskmanager-boardaccess-helper-doc-comment-overstates-coverage-3580]]
already found that `BoardAccessExtensions.cs`'s own doc comment overstates which
controllers pass `IsCustomer`/`TenantId` into `HasBoardAccessAsync`/`AccessibleBoardIds`
-- `ClickUpV2Controller.cs` was named explicitly as one of five gaps. Task 3581
(provisioning API for a tenant-scoped agent-key), written and shipped AFTER that review,
added a fresh doc comment to `ProvisioningController.cs` asserting the customer/tenant
model "is already enforced identically across every board-scoped controller, including
the ClickUp v2 compatibility layer" -- the exact same false claim, restated with more
confidence, in a different file. A live grep of `ClickUpV2Controller.cs` on `develop`
(2026-09-18) confirmed it: every board-visibility check there still calls the 3-arg
`HasBoardAccessAsync(UserId, boardId, IsAdmin)` / `AccessibleBoardIds(UserId, IsAdmin)`
overloads, with no `IsCustomer`/`TenantId` property even declared on the controller --
so the tenant-scoped agent-key genuinely 404s on every `/api/v2/...` route, exactly as
task 3606 (a "should we extend v2 access" decision ticket) reported.

**Why the false claim persisted:** task 3580's finding was fail-closed (no leak, just
unavailability) and out of scope for that PR, so it was logged to memory but never
turned into a TaskManager-side fix or even a corrective comment in the source. A later
task (3581) then wrote new code in an adjacent controller and asserted the OLD, already
wrong claim as background context -- with no grep to check it. Doc comments in this
codebase that describe cross-controller authorization coverage are asserted, not
verified, and nothing forces them to be re-checked when a new task touches the area.

**How to apply:** never trust a comment describing "every controller enforces X" in this
codebase (or probably any codebase) as ground truth, even a comment written recently or
by a careful-looking implementation -- grep the actual call sites every time before
building on top of the claim, especially when a task's own Problem statement leans on
that comment being true. When a review or refinement finds one of these stale claims,
consider fixing the comment itself in the same PR (task 3606's spec asks the ClickUpV2Controller
fix to also correct `ProvisioningController.cs`'s comment) -- leaving it uncorrected is what
let it get copy-pasted into a second file's assumptions this time.

Task 3606 itself resolved cleanly without a `needs input` round-trip: the owner had already
left a conditional answer on the task ("extend it if authorization is properly configured,
otherwise file follow-up tasks") rather than a flat yes/no. The refinement work was to
actually go verify the condition in the live codebase (grep the 4 controllers that DO
wire `IsCustomer`/`TenantId` correctly: TasksController, WorkItemsController,
BoardsController, AttachmentsController) and confirm the provisioned agent-key row (a
plain non-`IsAgent` customer-role identity, per `IamAuthorization.IsCustomer`'s own
deliberate exclusion of agent rows) fits the existing safe pattern with no new
actor-distinction logic needed -- then write the refined spec as an approved, scoped
implementation task rather than bouncing back to `needs input` a second time.

## Update 2026-09-19: implemented, PR #133

Mechanical fix, exactly as scoped: added `IsCustomer`/`TenantId` properties to
`ClickUpV2Controller` and threaded them into all 11 `HasBoardAccessAsync`/
`AccessibleBoardIds` call sites (same 5-arg pattern as `TasksController`). Also closed
the `GET space/{spaceId}/folder` leak (every folder was listed regardless of access —
now filtered to folders holding at least one board the caller can see) and corrected
`ProvisioningController.cs`'s doc comment.

**Reusable pattern found while running the full suite post-change:** extending an
intentionally-restricted access boundary can break an EXISTING test that encoded the
OLD restriction as a permanent design decision, not a temporary gap. `ProvisioningApiTests.
ProvisionWorkspace_agentKey_worksOnStartBoard_403OnBoardOutsideTenant` had a 12-line
comment explicitly justifying "v2 was DELIBERATELY left customer/tenant-blind" (citing a
doc file) and asserted `NotFound` on the agent-key's OWN board via v2 — a real regression
alarm the moment this task's fix landed (302 tests run, exactly 1 failure). The fix is not
to `git checkout` and pretend the test never existed, and not to treat a red test as an
automatic revert-and-stop signal — it's to read WHY the test encoded that assertion,
confirm the task at hand is the one intentionally reversing that decision (not an
accidental side effect), and rewrite the test's own comment + assertion to state the NEW
intended behavior. Skipping this check and just reverting the code to make the red test
pass would have silently un-shipped the whole task. General rule: when a task's stated
purpose is "extend/loosen an existing restriction," run the FULL test suite (not just a
filtered subset) before finalizing, and treat any failure whose comment explicitly
documents the restriction being loosened as a signal to update the test, not the code.
