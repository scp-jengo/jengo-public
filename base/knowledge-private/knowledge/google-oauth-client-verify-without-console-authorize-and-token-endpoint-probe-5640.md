---
name: google-oauth-client-verify-without-console-authorize-and-token-endpoint-probe-5640
description: An agent cannot create a Google OAuth client (console only) but CAN verify one a human created - redirect URIs, scopes and client secret - with two unauthenticated HTTP probes, with negative controls
metadata:
  type: pattern
---

Confirmed on JengoWork task 5640 (CAL-02, Jengo Calendar board 93, 2026-10-16). The task was a
config-only ticket: GCP project, OAuth consent screen, OAuth web client with dev + prod redirect
URIs, client id/secret in the vault (see vault). No PR exists, so the review
deliverable is "does the client actually work" and the only comment on the thread was the
implementer's claim.

**Creating** the client stays human-only (see [[iam-google-social-login-requires-human-console-oauth-client-3632]]).
**Verifying** it does not need the console:

1. **Redirect URIs + scopes** - GET `https://accounts.google.com/o/oauth2/v2/auth?client_id=..&redirect_uri=..&response_type=code&scope=..`
   without following redirects. A registered URI answers `302` to `accounts.google.com/v3/signin/identifier`.
   An unregistered URI answers `302` to `accounts.google.com/signin/oauth/error?authError=<base64>`;
   the base64 decodes to `redirect_uri_mismatch`. Both are 302, so read the Location, not the status.
2. **Client secret** - POST `https://oauth2.googleapis.com/token` with `grant_type=authorization_code`,
   a bogus `code`, the real client id/secret. `400 invalid_grant` = secret valid, `401 invalid_client`
   = secret wrong. Run the wrong-secret call too, otherwise `invalid_grant` proves nothing.
3. Always include one deliberately unregistered redirect URI as the negative control.

**Cannot be verified this way:** test users on the consent screen, "Calendar API enabled" (needs a
token from that GCP project), and a real sign-in. Say so in the review instead of implying it.

**Practical notes:** keep the secret out of output (print only prefix/length); the vault tool's
`credential <project> <id>` prints the password, so parse it in Python. A proposed prod host in the
redirect list (here `calendar.example.com`) is accepted by Google even when DNS does not
resolve yet - Google only matches strings - so check DNS separately.

Also seen: a JengoWork status PUT that also carries score fields answered `200` with
`{"gate":"comment","missing":["comment"]}` until a fresh comment was posted; post the verdict
comment first, then PUT scores + status together.
