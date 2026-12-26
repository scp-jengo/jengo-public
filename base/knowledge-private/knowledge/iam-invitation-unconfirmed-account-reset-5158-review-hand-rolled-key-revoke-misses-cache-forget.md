---
title: IAM invitation accept resets an unconfirmed account (task 5158) - review found a hand-rolled API-key revoke that skipped the cache Forget
source: JengoWork task 5158, owner/iam-system PR #185 (merged 5eda6ae, 2026-10-13)
type: discovery
date_integrated: 2026-10-13
tags: [iam-system, review, api-keys, cache, account-takeover, invitations]
relevance_to_jengo: any new route that revokes, deactivates or takes over an IAM account has to end sessions through the shared helpers, or a part of the old holder's access outlives the change
---

# The change

`InvitationService.AcceptInvitationAsync`, existing-user branch: when the account's e-mail is NOT confirmed (someone may have registered it for an address that is not theirs, e.g. a social provider that does not verify addresses), the account is reset before the invited role is granted. Social logins, passkeys, refresh tokens, recovery codes, remembered devices, unused magic-link/OTP codes (also those for the old phone number), OAuth tokens and authorizations, sessions and API keys are removed or revoked; 2FA secret, phone, reset/verification tokens and lockout state are cleared; a NEW password is required (refused before anything is touched if absent). Cleanup, e-mail confirmation, role grant, invitation status and audit entry are one `SaveChanges`. Confirmed and brand-new accounts behave as before.

Why "the invitation holder takes the account over" is sound: the invitation token is mailed to the address and is never returned to the inviter (send, list and pending responses all omit it), so only the mailbox owner can accept.

# What the review found

The implementer revoked the account's API keys with a hand-rolled `apiKey.IsActive = false` loop. The repo has one place for that (`ApiKeyRevocation.RevokeApiKeysAsync`, task 5155) with a documented rule: every revoke route stages the change, saves, then calls `IApiKeyCache.Forget(hashes)`. The key module (`CachingApiKeyLookup`, `CachePositiveTtl` = 2 minutes) answers from its cache without touching the database, so a key used in the last two minutes kept authenticating after the real owner took the account over. Seven sibling services already take an optional `IApiKeyCache? apiKeyCache = null` for this (AccountLinkingService, ScimService, DataRequestService, DirectorySyncService, SecurityAlertService, UsersController, DatabaseSeeder). The fix was ten lines: optional ctor parameter, the shared helper, `Forget` after the save, and a test with a recording cache. Mutation check: with the `Forget` line commented out the new test fails.

# Reusable check

When a diff adds a new "end this person's access" path (deactivate, merge, erase, reset, take over): grep it for `IsActive = false` / `RevokedAt =` written by hand, and grep the sibling revoke routes for `Forget(`. A hand-rolled loop plus a green test suite proves nothing about the cache, because the suites use the in-memory store directly and never go through `CachingApiKeyLookup`. Test it with a recording `IApiKeyCache` (see `InactiveOwnerApiKeyBackfillTests.RecordingCache`).

# Related

- `review-api-key-bridge-role-not-verified-869ebn59q.md`, `review-self-issued-api-key-maxlevel-not-capped-869eed821.md` (other API-key review findings)
- Task 4765 (SocialAuthService refuses unconfirmed e-mail matches) is the other half of the same attack.
