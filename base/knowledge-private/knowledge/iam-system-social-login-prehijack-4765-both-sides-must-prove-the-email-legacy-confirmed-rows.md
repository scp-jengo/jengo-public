---
title: IAM social login pre-hijack (task 4765) - matching by e-mail needs proof on BOTH sides; pre-4707 confirmed flags are unproven
source: JengoWork task 4765 (IAM board 44), TODO session 2026-10-02, PR owner/iam-system#165
type: pattern
date_integrated: 2026-10-02
tags: [iam-system, social-login, account-takeover, pre-hijack, email-confirmed, security]
relevance_to_jengo: any "link/match an identity by e-mail" code path (social login, SCIM, directory sync, invitation) has the same two-sided trust question
---

# Matching an identity to an account by e-mail: both sides must have proven the address

Task 4707 (PR #163) made `SocialAuthService.HandleCallbackAsync` match an existing account by e-mail only when the PROVIDER verified the address (Google `email_verified`, GitHub verified primary, Apple claim; Microsoft never). That checks one side. Task 4765 (PR #165) adds the other: the EXISTING account's own `EmailConfirmed` must be true, else the login is refused before any write.

## The attack (pre-hijack)
1. An attacker signs in with a provider whose address claim they control; auto-create makes an account for the victim's address with an unconfirmed flag, holding the attacker's provider link.
2. The real owner later signs in with a verified provider. Without the new check the e-mail match linked the owner's provider to the attacker's account; the attacker's own link still works, so the attacker is in the owner's account.
Same shape with a password registration for the victim's address that nobody confirmed.

## Fix shape
- One extra refusal in the e-mail-match branch, next to `RefuseUnverifiedEmailMatch`; no stored-data change (the ticket rejected the placeholder-e-mail alternative).
- Already-linked identities keep signing in (unverified Microsoft accounts work as before); explicit linking while logged in is untouched.
- Test trick: the harness needs two providers on ONE in-memory DB (`sameDatabaseAs:` param) - a per-provider throwaway DB cannot express "Microsoft created it, Google meets it".

## Residual gap worth remembering
Before the earlier fix, auto-create stored the confirmed flag for every provider, whether proven or not. Those legacy rows carry a flag that was never proven, so the new guard cannot see them; a read-only audit was filed first. General lesson: when you tighten what sets a trust flag, old rows written under the loose rule keep the flag - ask "what about rows already there" before calling the class closed.

## Who else sets EmailConfirmed (checked, not changed)
`AuthService.RegisterAsync` and bulk import store false; the only self-service way to true is `VerifyEmailAsync` (emailed token). Admin create, invitation acceptance, SCIM, directory sync and seeders store true by design (administrator/token vouched).

Related: iam-system-audit-tenant-scope-4714-shared-resolver-and-tenant-admin-role-set.md, iam-google-social-login-requires-human-console-oauth-client-3632.md
