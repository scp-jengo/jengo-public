# Identity-provider READ authorization (task 4739): refined; helpers are private on an unmerged PR and its own test pins the open reads

Task 4739 (board 44, found while implementing 4697) asks to restrict the identity-provider list and get-by-id actions to admins. Refined 2026-10-02 (value 8, effort 5, risk 20, intent_confidence 82), status `refined`. Nothing implemented.

## What the code check found (the ticket's "reuse the actor shape from the parent PR" was not reusable yet)
- The parent PR was still OPEN. The actor type and the tenant-admin check existed only on its branch, as PRIVATE methods of a service. A follow-up spawned from an in-review PR therefore needs the parent named as a HARD PREDECESSOR (merge first or stack on its branch): "reuse X from PR #N" is a claim to verify with `gh pr view N`.
- The parent PR's own test file ended with a test asserting that a plain user can still list providers, and its header said reads keep their existing behaviour. The follow-up has to turn that test around; a stacked branch will conflict on it otherwise.
- The shared service method behind the admin list also feeds an anonymous public endpoint (login page). Restricting reads must be done with new actor-aware methods; changing the shared one would break the public endpoint.
- The admin UI is the only other reader; its route guard has no role gate, and its error handler reads a different field than the API returns (cosmetic).

## Design defaults written into the spec (all low-stakes, so `refined`, not `needs input`)
Plain user gets 403 regardless of id (coarse gate first, like the writes); tenant admin sees own tenants plus platform-wide entries (read-only); foreign tenant or id gets 403; the tenant-admin role set stays consistent with the writes (a wider set elsewhere is a separate decision).

## Reuse
Any "follow-up found while implementing X" ticket: check whether X's PR is merged before trusting "reuse its helper"; read the parent PR's tests for assertions that pin the behaviour the follow-up will change; grep who else calls the shared service method.

Tooling note: a ~700 KB refinement skill file defeats `Read` (25k-token cap); grep the heading map, then read slices of at most 60 lines. In Git Bash use forward slashes in script paths (backslashes are eaten by MSYS).

Related: [[iam-system-identity-provider-management-authz-4697-put-replace-footguns-privileged-default-role-set]],
[[iam-system-audit-tenant-scope-4714-shared-resolver-and-tenant-admin-role-set]],
[[iam-system-resource-permission-write-gate-4717-privilege-before-existence-tenant-admin-from-userroles]].
