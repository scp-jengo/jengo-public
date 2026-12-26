---
title: Reviewing a WordPress OIDC SSO plugin - the callback trust gaps a "clean" phase-1 PR leaves, and how to prove them with a stub harness
source: JengoWork task 5804 (IAM board 44), owner/iam-system PR #207, review 2026-10-18
type: discovery
date_integrated: 2026-10-18
tags: [oidc, wordpress, sso, security-review, php, iam-system, verification]
relevance_to_jengo: Every Jengo site will get this plugin; the same five gaps recur in any hand-rolled OIDC relying party, and the proof technique needs no WordPress install.
---

# WordPress OIDC SSO plugin: callback trust gaps (task 5804, PR #207)

## Core claims
1. A phase-1 OIDC plugin can look complete (PKCE S256, single-use state, write-only secret, `wp_validate_redirect`, break-glass account protected) and still log a user into **someone else's** WordPress account. The gaps sit in what the callback *trusts*, not in the flow plumbing.
2. The five gaps to check on any hand-rolled OIDC relying party:
   - **email-match without `email_verified`**: grep the plugin for the literal `email_verified`; zero hits = unverified email can claim a pre-existing (possibly administrator) account, and the `sub` then gets linked to that account permanently.
   - **id_token optional**: nonce/sub checks wrapped in `if ( ! empty( $tokens['id_token'] ) )` are skipped when the token response simply omits it. And "nonce + sub match" is not validation: also `iss`, `aud`, `exp`. Skipping the signature is defensible only for a token received directly from the token endpoint over TLS (OIDC Core <ip-address> step 6), never skipping iss/aud/exp.
   - **state kept only server-side** (transient keyed by the state value): not bound to the browser, so login CSRF works (attacker authenticates as themselves, hands the callback URL to the victim). Needs a short-lived HttpOnly cookie compared at callback.
   - **IAM-only mode + no end-session**: WP logout lands on `wp-login.php?loggedout=true`, the "force IAM" hook redirects it to IAM, the IAM session is still alive, user is silently logged back in. Exempt `loggedout` (or implement end_session) before shipping IAM-only.
   - **"fallback to the form if IAM is unreachable"** needs an actual reachability probe; a discovery fetch that silently falls back to guessed `{issuer}/connect/*` URLs just redirects into a dead host.
3. Defaults are part of the security review: a spec that says "auto-provision default off" and a PR that ships `'auto_provision' => 1` is a finding, and `wp_dropdown_roles()` offers `administrator` as the provisioning default unless filtered.

## Verification technique (no WordPress, no IAM, ~60 lines of PHP)
Stub the ~25 WP functions the callback touches (`get_transient`/`set_transient`, `wp_remote_get`/`post`, `get_user_by`, `wp_set_auth_cookie`, `wp_safe_redirect`, `wp_die` -> throw), `require` the REAL plugin bootstrap, seed the state transient, feed `$_GET` + stubbed token/userinfo responses, call `handle_callback()` and print the recorded `wp_set_auth_cookie(...)` calls. Scenarios: (S1) `email_verified=false`, email = existing admin's, token response without id_token; (S2) id_token with wrong iss/aud/exp but right nonce+sub. Both issued a session. A `wp_die` stub that throws makes `fail()` paths observable. Same family as `headless-verify-wp-theme-hook-closure-via-whole-file-require.md`.

## Provider-side facts found while reviewing
- The userinfo endpoint can return `email_verified` with the `email` scope even when the id_token does not carry it; a task description saying "the IdP has no userinfo endpoint" may be outdated. Enforcing `email_verified` in a relying party then needs no provider change.
- Discovery had no `end_session_endpoint`, which is why the IAM-only logout loop could not be fixed on the plugin side alone.
- Seeding an app-role catalog per client switches on the provider's role gate for that client (only users holding one of those roles can sign in): defence in depth for a relying party that otherwise trusts email.

## Process notes
- `gh pr review --request-changes` fails with "Can not request changes on your own pull request" when the PAT in use owns the PR; post the review with `gh pr comment --body-file` instead.
- TaskManager API returned HTTP 429 with an empty body on a burst of GET/POST/PUT; a python retry-with-backoff script that first re-reads comments (to avoid a duplicate post) handled it. An empty body piped into `json.load` looks like a parse error, not a rate limit.
- IAM.API.Tests on this host: `PkceMethodsTests` (2 tests) fail with "At least one OAuth 2.0/OpenID Connect flow must be enabled" from OpenIddict options validation - not touched by PR #207; not yet A/B-checked on clean develop.

## Connections
- `iam-system-social-login-verified-email-4707-microsoft-never-verified-apple-claim-map-and-pre-hijack.md` (same email-verified class on the IAM provider side)
- `iam-system-social-login-prehijack-4765-both-sides-must-prove-the-email-legacy-confirmed-rows.md`
- `oidc-post-login-redirect-prefix-normalization-via-onticketreceived.md`
- Review-protocol branch ALT-AUTH-PATH-SKIPS-EXISTING-MFA-GATE (a new login path inherits identity mapping but not the checks of the primary path).

## Actionable takeaways
- For any OIDC client PR: grep `email_verified`, `'iss'`, `'aud'`, `exp`, and cookie use at the start-of-flow before reading anything else.
- Run the stub harness against the real class instead of trusting the PR's "how to test" prose.

## Update 2026-10-18 (round 2 review, APPROVED + merged e2fc93f): a mode switch must be enforced at the endpoint, and "IAM unreachable" cannot be answered from a cache

Round 2 fixed all six findings above and each fix had a test. Trying to break the NEW code found two more gaps that the implementer's 157 tests and the first review both missed. Both are reproducible in ~25 lines of PHPUnit on the existing `JengoTestCase` fixtures (use a throwaway `ReviewProbeTest.php`, delete it afterwards).

1. **Mode/kill switch enforced only in the presentation layer.** "WordPress only" and the wp-config `JENGO_IAM_SSO_BYPASS` constant made `effective_login_mode()` return `wordpress`, which hides the button, but `start_authorization()` and `handle_callback()` (plain `wp-login.php?action=...` URLs) never asked for the mode. Probe: set mode `wordpress`, run a full `sso_login()`, session issued for the matching user. The switch exists for the moment IAM is suspect (compromised, misconfigured), which is exactly when it must refuse. Fix: `refuse_when_sso_is_off()` in both endpoints (after the not-configured check so that message still wins), plus a test for a flow started before the switch was flipped. Review question to ask of any feature toggle: *grep every entry point of the feature for the toggle, not just the UI that renders it.*
2. **Fallback keyed on a cached config document.** `is_available()` = "a discovery document exists". The document is cached 12 h, so after normal operation an IAM outage left `wp-login.php` redirecting into the dead host; the "form when IAM is unreachable" fallback only worked on a cold cache (misconfigured issuer). All the unreachable-tests started with `discovery_up = false` from the first request. Probe: first visit with IAM up (redirect, document cached), then `discovery_up = false`, second visit still redirects. Fix: `is_reachable()` = live fetch of the discovery URL remembered for 60 s (and seeded by `get_discovery()` itself so a cold cache costs one request, not two). INSTALL.md had already claimed the behaviour. General rule: *an "is X up" check that reads a cache answers "was X up when the cache was filled".* Test the warm-cache-then-outage order, not only the cold start.

Other things verified in round 2 that are reusable:
- **Check the validator against the live IdP's real keys, not just generated test keys.** `curl <issuer>/.well-known/openid-configuration` and the `jwks_uri`, then run the plugin's `jwk_to_pem()` on each key and compare it with the public key inside the JWK's own `x5c` certificate (`openssl_pkey_get_details`). Real IdP shape seen: issuer with a trailing slash and endpoints outside the issuer path, one RS256 `use=sig` RSA-2048 key with a `kid`, so a trailing-slash-tolerant issuer compare and kid lookup are the right shape. Cheap and catches encoding bugs a self-generated JWKS cannot.
- Nothing else in the estate called the provider's logout stub (rg over all client repos), so turning it into a real end_session endpoint broke no client. Do this grep before changing any shared IdP endpoint's behaviour.
- `PkceMethodsTests` (2) confirmed red on untouched develop `fb62a16` via a separate detached worktree, closing the round-1 open question.
- TaskManager `completion_evidence` gate: the first `PUT status=testing` returned 422 `evidence_unverifiable` ("GitHub could not be reached", it asks GitHub server-side whether the task's PR exists). Retrying once after a short while worked; nothing was wrong with the work. A zip uploaded via `POST /api/items/{id}/attachments` (multipart field `file`) is versioned by file name, so a rebuilt zip needs a new version in the name (here 1.1.1).
- Reviewer-fixes on the PR branch are worth the extra 30 minutes when the gap is small and mechanical: the alternative is another multi-hour CHANGES REQUESTED round. Keep each fix to one guard + tests that fail without it, bump the plugin version, say exactly what changed in the PR comment.
