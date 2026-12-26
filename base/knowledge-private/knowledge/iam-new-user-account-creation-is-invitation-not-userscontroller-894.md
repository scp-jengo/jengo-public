---
title: IAM new-user account creation is the invitation flow, not UsersController — and Jengo holds no SuperAdmin credential for it
date: 2026-08-30
task: JengoWork 894 (Notaris & Testamenten board, "give [client] access")
---

## What this documents

A "give team member X an IAM account" ticket (task 894: [client] needs `tasks.a client project.com`
access) wrote its own Technical notes claiming account creation "loopt via IAM-admin-tooling
(UsersController, SuperAdmin-only)". Checking the actual `iam-system-base` source
(`src/IAM.API/Controllers/`) showed that claim is wrong about *which* endpoint, though right
about the practical conclusion:

1. **`UsersController.cs` has no create-user endpoint at all** — only get/update/list/
   deactivate/assign-role, all `[Authorize(Roles="SuperAdmin")]`.
2. Real account creation lives in two other places:
   - A public self-registration endpoint: creates a bare account with no role/tenant;
     needs email verification before login works.
   - An invitation endpoint, restricted to admin-level roles, taking email, tenant, role and
     expiry. The invitee self-accepts via a token link to set their own password. This is the real onboarding path (it's the only one that assigns a
     role/tenant), and it's what a human-with-role would use via the IAM UI or API.
3. **Jengo's vault holds no IAM admin-role credential today**, so Jengo cannot call the
   invitation endpoint itself.
4. The public registration path IS technically callable with no credential — but using
   it would mean Jengo choosing/setting [client]'s password on her behalf, which directly
   conflicts with this class of ticket's own review requirement ("no shared/hardcoded
   password, no credential in a repo or comment"). Don't use it as a workaround.

**Conclusion for this class of ticket:** creating a new human's IAM account with a real role is
genuinely human-only — not because of a UI-vs-API distinction (there IS a usable API), but
because the only role-assigning path requires a credential Jengo doesn't hold, and the
credential-free path would make Jengo the one setting a real person's password. Route to
`needs input` + `HUMAN_ONLY:`, naming the exact ask ("send an IAM invite to `<email>`") rather than a vague "create her an account."

## The BoardAccess half IS agent-doable, but only after her first login

`TaskManager.Api`'s `BoardsController.cs` (`GET/POST/DELETE /api/boards/{id}/access`) has no
role field and grants access to an *already-known* TaskManager `userId`. That user row is
auto-upserted only on her first successful OIDC login (`Program.cs`, keyed on OIDC `sub`) — so
`POST /api/boards/{id}/access {userId}` is a same-session, Jengo-doable follow-up the moment
`GET /api/users` shows her name, not before. Confirmed live 2026-08-30: `[email removed]`
had no TaskManager user row yet, and board 22 access listed only the `Jengo` agent user.

## Reuse

Next "give team member X an IAM account" ticket: check `GET /api/users` (taskmanager) for the
person's email first — if absent, the invitation half is the blocker, not the board-access
half. Don't assume the ticket's own Technical notes correctly names the blocking endpoint;
verify against `iam-system-base`'s controllers directly, the same discipline
[[iam-new-client-onboarding-recipe-and-vault-credential-scope-gap-1023]] already applies to
app-onboarding tickets citing a vault credential ID.
