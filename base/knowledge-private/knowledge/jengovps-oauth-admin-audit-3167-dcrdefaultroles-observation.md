---
title: Internal VPS OAuth admin audit (task 3167) — clean result + DcrDefaultRoles observation
source: JengoWork task 3167, audit of the OAuth service's user store
type: discovery
date_integrated: 2026-09-19
tags: [security, oauth, audit, access-control]
relevance_to_jengo: documents the admin-role audit method for Jengo's own VPS OAuth service and flags a possible latent over-broad default that a future audit should re-check
---

# Internal VPS OAuth admin audit (task 3167)

## Core Claims
1. The OAuth service's user store held only 2 accounts as of 2026-09-19: the owner (admin+agent+reader, approved) and one `reader`-only account.
2. No unauthorized admin existed, so the audit required zero corrective action.
3. Other team members had no accounts on this server at all (grepped the whole service tree for their emails, zero hits outside the user store).
4. The service's `OAuth.DcrDefaultRoles` setting is `["admin","agent","reader"]`. This is the ceiling of roles a Dynamically-Registered OAuth *client* (not user) may request, per the per-client `AllowedRoles` arrays in the clients file. It does not appear to auto-grant admin to a *user*, since the actual user role still comes from the user store, but any client allowed to self-register via DCR can request tokens scoped up to admin if the authenticating user holds admin.

## Key Concepts
- **User store vs clients file**: two separate role surfaces in this OAuth service. User-store roles are the real authorization ceiling per human identity; the client `AllowedRoles`/`DcrDefaultRoles` gate what an OAuth *client application* may request, intersected with the authenticated user's own roles at token-issuance time (inferred from field naming and structure, not verified against the C# logic because the source repo was not checked out locally).

## Implications for Jengo
- Future admin-role audits should re-check both surfaces: user-level roles (this task's scope) AND whether `DcrDefaultRoles` ever gets treated as a default GRANT to new self-registering *users* rather than just a client-scope ceiling, which would be a real escalation path. This needs the service's C# source to confirm.

## Actionable Takeaways
- If a future task needs to verify the DCR-default-role concern, first get a real checkout of the service source (the registry path was stale/laptop-only) and grep for where `DcrDefaultRoles` is actually consumed.
