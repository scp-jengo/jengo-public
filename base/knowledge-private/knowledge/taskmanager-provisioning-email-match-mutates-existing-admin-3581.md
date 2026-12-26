---
title: Email-match user reuse silently mutates an unrelated existing identity's IamRoles/TenantId
source: JengoWork task 3581 (taskmanager PR #117 review), 2026-09-17
type: discovery
date_integrated: 2026-09-17
tags: [code-review, authorization, idor-adjacent, taskmanager, identity-provisioning]
relevance_to_jengo: adds a review checklist pattern for the growing family of
  "review-task-shaped" findings already embedded in the orchestration prompt
  (SELF-SERVICE API-KEY MAX-LEVEL, FAIL-OPEN-DEFAULT-ON-EXISTING-RECORDS, etc.) —
  this is a new, distinct shape: a SIBLING mechanism in the same codebase already
  established the correct policy for the exact same operation, and the new code
  violates it.
---

# Email-match user reuse silently mutates an unrelated existing identity's IamRoles/TenantId

## What happened

Reviewing a PR that adds a provisioning API (tenant, start board and tenant-scoped
agent key in one call). The new endpoint links a supplied email to an existing `User` row by
case-insensitive email match — intended to find the pre-provisioned placeholder row
for a person who hasn't logged in yet. But the "existing user" branch has **no check
that the matched row is actually that placeholder**:

```csharp
else
{
    user.TenantId ??= tenant.Id;
    var roles = user.IamRoles.Split(',', StringSplitOptions.RemoveEmptyEntries);
    if (!roles.Contains("customer", StringComparer.OrdinalIgnoreCase))
        user.IamRoles = string.Join(",", roles.Append("customer"));
    await _db.SaveChangesAsync();
}
```

If `userEmail` happens to match ANY existing row — e.g. an internal admin's own
account (`TenantId` is null for virtually every internal user, so `??=` sets it) —
this unconditionally adds `"customer"` to their `IamRoles`. `IamAuthorization.
IsAdmin` explicitly excludes any customer-role claim holder. Since personal API-key
sessions are never re-federated from IAM (only cookie sessions are, per this
codebase's own `Program.cs` middleware comment), the admin's personal key silently
stops being treated as admin the moment this endpoint is called with their email —
until their next real browser login. Confirmed with a throwaway test on a local instance:
provisioning with an existing admin's email added `customer` to their roles, and their
personal key then lost admin rights. The finding was raised in review.

The code's own comment claimed this "only WIDENS access" — false for IamRoles:
adding `customer` actively narrows an existing admin's effective permissions.

## The tell that made this fast to find

The SAME codebase already had a sibling mechanism solving the exact same problem
(`IamUserSyncService.cs`, task 1736) — matching an IAM-provisioned user by email and
updating an existing row in place — and its own doc comment explicitly states the
opposite policy:

> "NEVER elevates: only Email/Name/IsActive are mirrored — IamRoles stays empty
> until a real login snapshots the token's role claims..."
> "Deliberately untouched: IamRoles (login-only snapshot — copying roles here could
> elevate someone who never logged in), Subject, IsAgent, TenantId."

Whenever a diff adds a NEW "match an existing identity row by a weak key (email) and
mutate its authorization-relevant fields" operation, grep the codebase for any
EXISTING mechanism doing the same kind of match — a sibling sync service, a
different provisioning endpoint, an admin-invite flow. If one exists and its own
comments/tests establish a "never touch these fields on an existing row" policy,
that policy is a strong signal for what the NEW code should also do, and a
divergence from it is a real, in-scope finding, not a style nit.

## Generalized review checklist entry

**IDENTITY-REUSE-BY-WEAK-KEY IGNORES SIBLING'S NON-ELEVATION POLICY CHECK**: when a
diff resolves "does this identity already exist" via a weak/spoofable key (email,
a display name, a phone number — not a cryptographic subject/id) and then WRITES to
that matched row's authorization-relevant fields (roles, tenant, scope), check:
1. Does the matched-row branch verify the row is actually the expected placeholder
   shape (e.g. `Subject == ""`, no roles yet) before mutating it, or does it match
   and mutate unconditionally?
2. Does a sibling identity-sync/provisioning mechanism in the same codebase already
   solve an analogous "link by weak key" problem? If so, read its own doc comments/
   tests for an explicit non-elevation policy and diff the new code against it.
3. Verify live with a throwaway test: seed an existing privileged identity (admin,
   agent) matching the weak key the new endpoint accepts, call the endpoint, and
   check whether that identity's authorization fields changed and whether their
   OWN unrelated session type (e.g. a non-federated personal API key) is now
   affected.

Fix direction: only widen/link when the matched row is confirmed to be the expected
un-elevated placeholder; otherwise fail closed (400/409) rather than silently
mutating an already-privileged, unrelated identity.

## Cross-references
- [[iam-service-account-creation-permissions-1496]] — same
  general family (a credential/identity mechanism trusts a caller-supplied value
  further than it should), different specific mechanism (self-service issuer gate
  vs. identity-reuse-by-email).
- The big orchestration review-prompt already has ~70 named checks in this genre
  (FAIL-OPEN-DEFAULT-ON-EXISTING-RECORDS, SELF-SERVICE API-KEY MAX-LEVEL NOT CAPPED,
  etc.) — this is a new, distinct addition: the giveaway signal is a SIBLING
  mechanism in the SAME codebase already having solved the identical matching
  problem with an explicit non-elevation policy, making the divergence checkable in
  minutes rather than requiring fresh threat-modeling.
