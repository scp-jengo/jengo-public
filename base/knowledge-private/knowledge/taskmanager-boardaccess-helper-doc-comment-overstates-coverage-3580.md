---
name: taskmanager-boardaccess-helper-doc-comment-overstates-coverage-3580
description: taskmanager BoardAccessExtensions doc comment claims every board-scoped controller enforces tenant/customer rules, but several secondary controllers never pass the customer/tenant arguments — fail-closed, not a leak, but a completeness gap for any future customer-facing work
metadata:
  type: project
---

Confirmed 2026-09-17, task 3580 (PR #116, self-serve tenant boards) review.

`TaskManager.Api/Data/BoardAccessExtensions.cs`'s class doc comment states: "every
board-scoped controller (boards, items, tasks, attachments, the ClickUp v2 compatibility
layer) enforces the same rule" (customer access = tenant membership). This is **not
actually true** in the codebase as of PR #116: `HasBoardAccessAsync`/`AccessibleBoardIds`
calls in five secondary controllers still use the old 2-3 arg
overload with no `IsCustomer`/`TenantId` — meaning a customer principal hitting any of
these gets treated as `isCustomer=false, isAdmin=false`, falls through to the
`BoardAccesses` grant-row check, finds nothing (customers never get grant rows — their
access is tenant membership only), and gets 404/empty. This is **fail-closed** (no
cross-tenant leak, just unavailability), so it wasn't a blocking finding for task 3580,
whose own Done-when never asked for customer access to the ClickUp-v2 compat layer or
analytics. But it means the doc comment's claim is currently false, and a future task
that wires customer/tenant access into ANY of these five controllers needs to add the
`IsCustomer`/`TenantId` args explicitly — don't assume the shared helper's doc comment
describes current reality, verify with a grep first (`grep -rn "HasBoardAccessAsync\|
AccessibleBoardIds" TaskManager.Api/Controllers/`).

**Separately**: task 3580's own Done-when literally said "alle bestaande boards migreren
naar de default-tenant" (migrate existing boards to the default tenant), but there is no
literal "default tenant" `Tenants` row anywhere in this codebase — `Board.TenantId == null`
is the pre-existing "internal" convention established by task 460, and PR #116 correctly
left it that way rather than inventing a new default-tenant entity. This is a reasonable,
non-literal reading (confirmed consistent with `BoardAccessExtensions`'s own doc comment:
"another tenant's board" vs "internal board (`TenantId == null`)"), but worth flagging if
a future refinement pass takes the "default-tenant" wording literally and goes looking for
a `Tenants` row that will never exist.

**How to apply:** when reviewing or refining a taskmanager customer/tenant-facing task,
(1) don't trust `BoardAccessExtensions`'s doc comment's controller list as ground truth —
grep every controller yourself; (2) read "default-tenant" in older task descriptions as
"the existing null-TenantId internal convention," not a literal DB row, unless a task
explicitly asks to introduce one.
