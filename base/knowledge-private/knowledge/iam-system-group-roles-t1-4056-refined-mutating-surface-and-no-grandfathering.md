---
name: iam-system-group-roles-t1-4056-refined-mutating-surface-and-no-grandfathering
description: Refining "enforce group roles" (task 4056, T1 of 3834): count the whole mutating surface, watch upserts that act as self-promotion, treat group-to-permission-role attach as the real escalation vector, and never grandfather never-enforced role rows into authority
metadata:
  type: project
  date_integrated: 2026-09-24
  tags: [iam-system, refinement, groups, authorization, backfill, privilege-escalation, 3834]
---

# Group roles (task 4056): what the ticket did not say

**Source:** JengoWork task 4056 (IAM board 44), backlog refinement 2026-09-24. Refined to value 21 / effort 8 / intent_confidence 80, status `refined`. Parent plan: [[iam-hierarchy-approver-routing-gap-vault-approval-machinery-3834]]. Tenant facts are already recorded in [[iam-system-manager-link-4057-refined-user-has-no-tenant-ensurecreated-alter-table]] and [[iam-system-tenant-claim-missing-from-interactive-oidc-login-869ev451f]].

## Findings
1. **The mutating surface was seven actions, not one** (create, update, delete, add member, remove member, attach role, remove role). The ticket's "including any bulk/import path" was empty: a single service was the only writer of memberships, so enforce in the service and any future path inherits it.
2. **An add-member upsert is a self-promotion path.** With no change-role action, re-adding an existing member overwrites their role, so "re-add me as owner" is a one-call promotion and re-adding the last owner as a plain member is a silent demotion. Role-change and last-owner rules must be enforced there.
3. **The strongest escalation vector is not membership at all:** attaching a permission role to a group lets every member inherit it. Gate attach/remove to the platform admin, and require the request's tenant to equal the group's tenant. Create likewise must not trust a tenant id from the body.
4. Before tightening, check who calls the API: if nothing does, tightening is non-breaking. Read actions that are unscoped across tenants were left out of scope and flagged in the task comment.
5. A free-form role string that is never validated means new authorization comparing role text must validate on write and treat existing rows defensively (case, unknown values).

## Reusable principle: do not grandfather never-enforced authority data
When you retrofit enforcement onto a column that was never enforced, every existing value was writable by anyone, so none of it is evidence of a real grant. A backfill that "promotes the earliest admin to owner" would launder whatever an attacker or a mistake wrote into the highest authority. Chosen instead: the backfill removes nothing and promotes nobody; groups with no active owner are listed for a global admin who decides. Same shape as [[iam-service-account-creation-permissions-1496]].

## Spec decisions taken as defaults (posted as unconfirmed on the task)
- Global admin = the top platform role (repo convention); tenant-level operational roles get no group authority by role.
- Group creation needs tenant membership or the global admin.
- No self-leave exception: only owner/admin/global admin remove members (literal reading of the Done-when).

## Process notes
- A pre-seeded spec was too long for the 2485-character cap; drop the plan background to one line first, keep technical notes at most 25%. An assert on the CRLF-inflated length before the PUT prevented a bad write on every pass.
- A description PUT with name+description+value+effort left status at `backlog`; the explicit status PUT was needed, as in [[jengowork-refined-auto-advance-blocked-by-extra-score-field-3054]].
- Verify-trim-advance pattern for pre-seeded backlog: [[jengowork-lango-board64-preseeded-backlog-verify-trim-advance-3150]].
