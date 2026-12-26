# Jengo IAM as an OIDC provider: what a third-party client (WordPress SSO plugin) can NOT rely on yet

Found while refining task 5804 (WordPress plugin: SSO via Jengo IAM, login mode WordPress / IAM / Both).
Verified against `iam-system` origin/develop and its discovery document on 2026-10-18.

## What is there
- Authorization code flow + refresh + client credentials; PKCE S256 only; RS256 id_token; JWKS at `/.well-known/jwks`.
- Endpoints sit OUTSIDE the issuer path (`/connect/authorize`, `/connect/token` on the host root, issuer is `.../auth/`).
  A client must read them from the discovery document, never build them as `issuer + path`.
- Scopes: openid, profile, email, roles, tenants (+ resource scopes). `roles` claim = all active IAM role names.
- Per-client PKCE is enforced with `Requirements.Features.ProofKeyForCodeExchange` in `DatabaseSeeder`, not globally.

## OIDC checklist for any provider before a client depends on it
1. **`end_session_endpoint`:** check it is advertised and that logout also ends the provider's own session, otherwise
   RP-initiated logout from a client cannot end the provider session.
2. **`userinfo_endpoint`:** check it is advertised; if not, the client must take claims from the id_token.
3. **`email_verified` in the id_token:** "match local user by verified email" is unsafe until the id_token carries it.
4. **Client registration path:** check whether clients can be created through an API or only through seeded code
   (PR + deploy). Each new site needs a confidential client, PKCE required, exact redirect_uri.
5. **App-role gate:** where access gating is opt-in per client (a role catalog), a relying party that
   auto-provisions local accounts must define its catalog first, otherwise the gate does not restrict who can sign up.

## Reuse
Before specing any "log in with <our IdP>" client (WordPress, other CMS, partner app) check these five points first.
Fold any provider-side fixes into the client task or land them as a separate provider PR first.
