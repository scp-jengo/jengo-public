---
title: Membership-scoped tenant endpoints - the creator loses their own creation, and token scope is ignored
source: review of an authorization pull request in an identity service, 2026-10-10
type: pattern
date_integrated: 2026-10-10
tags: [authorization, review-check, tenants, idor]
relevance_to_jengo: any authz PR that scopes an endpoint to "the caller's tenants" tends to show the same two gaps when the scoping source is a membership table
---

# What happened

A pull request limited tenant update and create-under-parent to an administrator or a manager role-holder on the tenant (or an
ancestor), and limited list / get / hierarchy reads to the tenants the caller has a membership row in (plus descendants).
It was merged. All done-when items held; most of the new tests failed against the previous controller (checked by restoring the
old controller, rebuilding and running, then restoring the new one).

# Two gaps found with throwaway probes (neither blocked the merge)

1. **Creator orphaning.** Create stays gated by a global role claim, but read and update are now gated by a per-tenant membership
   row. A role-holder who creates a *root* tenant gets success on create and then "not found" on read and update of it: nothing
   grants the creator a membership row in what they just made. Under a managed parent this is hidden by the ancestor rule. Review
   check: for any endpoint moved from role-claim to membership gating, run create -> get -> update as the creator. The fix is a
   decision, not a refactor: root creation platform-admin only, or auto-grant the creator an owner row.
2. **Token scope ignored.** The new checks read only the user id and the membership table. The repo's central tenant authorizer
   also narrows by a tenant claim, API-key scope and refuses machine tokens. A token pinned to one tenant for a user in two
   tenants could still reach the second; a machine token got an empty list. The task asked to reuse an existing member-action
   resolver with the same limits, so it was not a blocker; a follow-up can move reads onto the central authorizer.

# Mechanics worth reusing

- API-key principals can carry the owner's user id and no role claims, so role-attribute checks already block keys on writes;
  reads that only look at the user id hand a key its owner's memberships regardless of the key's own scope.
- When the target branch moves during a long review (other PRs merging), each merge may conflict only in a shared progress log
  that every PR appends to. Resolve by keeping both sides in a byte-safe script, check the diff shows no removed lines, rebuild,
  rerun the full suite before pushing.
- A comment gate on the task tracker rejects the status move until a comment from this run exists: post the verdict comment first,
  then retry the move once.
