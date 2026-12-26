---
name: legal-platform-auth-roles-3762-lango-is-not-an-idp-iam-now-has-consumer
description: Task text saying "Jengo IAM (Lango)" conflates two systems - Lango is an action-access broker, the SSO target is iam-system (OpenIddict) which now has a real consumer (jengo-live-meeting)
metadata:
  type: project
---

# Legal Platform 3762 (auth + roles): "Jengo IAM (Lango)" is two different systems

**Date:** 2026-09-20 - **Task:** 3762 (JengoWork board 70), refined to `refined`, value 34 / effort 13 / intent_confidence 62.
**Related:** [[legal-platform-board70-roadmap-repo-state-and-mangled-path-3765]], [[iam-system-not-yet-consumable-no-real-integration-surface-1329]], [[iam-system-tenant-claim-missing-from-interactive-oidc-login-869ev451f]]

## Findings

1. **Lango is not an identity provider.** `C:\projects\lango` (board 64) is an identity-aware *action* broker /
   policy plane (default deny, `RequireApproval`, hash-chained audit). It *consumes* IdPs (OIDC, SAML, LDAP,
   "JengoIam" home realm). A ticket asking an app to "single sign-on with Jengo IAM (Lango)" means the IdP,
   which is `iam-system` (OpenIddict). Say so in the spec instead of asking the owner.
2. **iam-system now has a real consumer, so the 1329 verdict ("zero consumers") is stale.** `jengo-live-meeting`
   `server.js` runs a confidential-client auth-code flow (`IAM_ISSUER`, `IAM_CLIENT_ID`, `IAM_CLIENT_SECRET`,
   `/connect/authorize`, `/connect/token`) and is verified live. No issuer URL is written in the knowledge base,
   so a live SSO round trip still needs a client registration - keep that a manual check, test the callback
   against a stubbed issuer.
3. **IAM interactive tokens carry no tenant claim** (see the 869ev451f note), so a multi-tenant app must keep
   tenant + role in its own table keyed by the IAM `sub`, not trust a token claim.
4. **Auth spec for the platform:** Done-when items are no default accounts, salted password hashing with
   upgrade-on-login, expiring tokens, and one central role check instead of inline role tests per route.
5. **Chain order matters:** 3761 (tenant foundation) -> 3762 (this) -> 3763 (dossier engine). 3763 is *downstream*
   of 3762, so only 3761 is a HARD PREDECESSOR here; the invite/role-assignment UI is 3767.

## Judgement call worth remembering

Clients (members of the public) were spec'd to keep e-mail + password, staff/admin to use IAM SSO. Recorded as an
explicit open point in the confidence comment (62%), not escalated to `needs input`: there is a sensible default and
a one-letter correction from the owner costs nothing.

## Reuse

Any ticket saying "integrate with IAM/Lango": read Lango's README first to see which role it actually plays, point
the SSO at iam-system, and check `jengo-live-meeting/server.js` for the working OIDC client shape.
