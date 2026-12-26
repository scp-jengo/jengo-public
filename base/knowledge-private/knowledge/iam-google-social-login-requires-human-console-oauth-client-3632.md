---
name: iam-google-social-login-requires-human-console-oauth-client-3632
description: Wiring Google login into iam-system's SocialAuth is code-complete already, but activating it always needs a human Google Cloud Console action — no vault credential can create/authorize an OAuth client
metadata:
  type: project
---

Confirmed on JengoWork task 3632 (Jengo Cloud Workspace board 31, letter C in the
commercial-control-plane epic 3629), reviewing two merged PRs on the cloud-plane repo.

**Mechanism:** iam-system already has everything code-side for social login
(`SocialAuthController`, `ISocialAuthService`, `IdentityProvider` entity). Turning on a new
provider (Google or otherwise) is purely a DATA action: insert an `IdentityProvider` row
(Type=Google, IsActive=true, real ClientId/ClientSecret). Nothing in the C# needs to change.
`SocialAuthController.GetAuthorizationUrl` takes the `redirectUri` from the CALLING
CLIENT, not from IAM config — so whichever app initiates the flow (IAM's own hosted login
page, in the observed case) controls the callback URL, and that exact URL must be present in
the Google OAuth Client's "Authorized redirect URIs" in Google Cloud Console.

**Why this can't be finished by an agent alone:** creating a Google OAuth 2.0 Client (Web
application type), configuring/publishing its consent screen, and adding an authorized
redirect URI are Google Cloud Console actions tied to a human Google account with project
access. No credential in the vault grants this — checked the vault
exhaustively: the only Google OAuth client on file belongs to another product, scoped to a different GCP project and a different
domain's callback paths. Reusing it for IAM
would still require adding a new authorized redirect URI in that same Console project —
still a human action, just a smaller one than creating a client from scratch.

**How to apply:** any future lettered task in epic 3629 (or elsewhere) that needs a NEW
external OAuth login provider (Google, Microsoft, GitHub, Apple — same `IdentityProvider`
entity) will hit the identical wall. Don't re-diagnose it as a code gap — check straight
away whether a suitable OAuth client already exists in the vault for the right domain and
redirect path; if not, this is a `needs input` item for the owner (create/authorize a client
in Console, or delegate access), not a `todo` for an agent. See
[[jengo-cloud-plane-epic-3629-letter-to-task-id-map-plus-3643-blocked-on-m]] for the epic's
letter-to-task map this sits inside.
