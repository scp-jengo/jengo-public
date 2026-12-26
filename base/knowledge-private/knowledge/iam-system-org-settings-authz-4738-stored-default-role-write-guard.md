# IAM 4738: a write-side role guard does not protect rows that were written before it existed

**Task:** JengoWork 4738 (board 44), refined 2026-10-02. An organisation-settings write stored a default role id with only an existence check.

## What the refinement found beyond the ticket
- The ticket asks for 403 on GET/PUT plus a 400 on privileged/foreign `DefaultRoleId`. All of that is write-side.
- A bulk-invite consumer reads the stored default role id and invites with it, and its only role check is a denylist of one name. So a privileged default role already saved through the old open write keeps working after the write guard ships.
- Same lesson as PR #144 (4697), where login auto-create also refuses a privileged default role from a row that predates the rule. Spec for 4738 therefore carries a consume-side Done-when: bulk invite rejects a stored privileged/foreign default role with a per-row error.

## Reusable rule
When a security ticket adds validation on write for a stored reference (role id, scope, URL), grep who CONSUMES the stored value and add the same check there. Existing rows were written under the old, open rules.

## Series facts (IAM authz tasks 4697/4701/4702/4714/4738)
- `PrivilegedRoles` + the active-`TenantAdmin` UserRoles check exist only on open PR #144 (branch `fix/4697-identity-provider-authz`); the check is private in `SocialAuthService`, so later tasks must extract a shared helper. Sequence 4738 after #144.
- Tenant-admin role set differs per PR: #144 = TenantAdmin only; #146 (4714) and #148 (4702) = TenantAdmin + BuildingOwner + BuildingManager. 4738 follows the ticket (TenantAdmin only); widening is a one-place change.
- Refinement description hard cap is 2485 chars; a 6-section spec with technical notes needed two trims to fit. Draft against the cap up front.

Related: `iam-system-webhook-connect-callback-and-tenant-gate-4702.md`.
