---
title: OAuth consent page reflected XSS survives an allowlist fix (host-only allowlist) - taskmanager 4272
source: JengoWork task 4272 review of <github-org>/taskmanager PR #176 (merged 78f58af, 2026-09-25)
type: discovery
date_integrated: 2026-09-25
tags: [taskmanager, oauth, mcp-connector, xss, security-review, allowlist, mutation-check, jengo-components]
relevance_to_jengo: Hand-rolled OAuth consent pages that share one code origin can share one output-encoding bug; a shared reference component that encodes every field avoids it.
---

# OAuth consent page reflected XSS survives an allowlist fix

## Core Claims
1. A redirect ALLOWLIST that matches only the HOST (`chatgpt.com`, `claude.ai`) leaves the redirect's path, query and every other authorize parameter (`client_id`, `state`, `code_challenge`) attacker-controlled. Closing "code goes to evil.example" does not close "attacker script runs on the consent page".
2. A hand-rolled consent page interpolated several authorize parameters into HTML attributes and a link unencoded (only some fields were encoded), with no CSP, so a crafted authorize URL reflected raw script for a signed-in user. Any client id string was accepted, so no registration was needed to reach it.
3. It was pre-existing (identical on develop), outside PR #176's diff and outside the task's Done-when, but it sits in the function the PR claims to seal and turns "lure a signed-in admin to /oauth/authorize" (the task's own attack chain) into full session takeover, which is worse than the bypass being fixed. Fixed in the same PR: HTML-encode every reflected value and the deny link; browser decodes entities on submit so the form round-trips exact values.
4. The PR's tests were service-level (`IsAllowedRedirect`, `ValidateRedirect`, PKCE, store cap). Nothing exercised the controller wiring: consent-POST deny path, token binding over HTTP, full dance. The Done-when asked for "volledige OAuth-dance test" and negative tests; both were missing.

## Method that worked (reusable)
- **Mutation check both ways.** Write the exploit tests + legitimate-flow tests, run them against the PR head (all green) AND against a detached worktree of the vulnerable base. Expected: exploit tests fail, legitimate-flow tests pass. Result here: 7 exploit tests failed on base (unauth deny redirects to the registered host, unauth "authorize" with a pasted key mints a code, no token binding, off-allowlist accepted), 6 legit-flow tests passed on both. That single run proves the vuln was real, the fix works, and the connector flow is unchanged - the three claims a security review must make.
- **Auth in WebApplicationFactory tests**: `Auth:DevUser` + `GET /api/auth/login` gives a real cookie session (non-admin -> consent falls back to paste-a-tm_-key); seed a `tm_` key directly in the DB (see `SelfServiceApiKeysTests.AdminAgentAsync`); an `Authorization: tm_...` client covers the API-key transport branch. Cookie is `SameSite=Lax` (Program.cs:65), which is what makes "auth check before redirect" a real CSRF boundary for the consent POST.
- **Ask "what else on this page reflects request input?"** after the primary fix is verified. A throwaway probe test (delete before commit) that prints the response lines containing the payload takes two minutes.

## Non-blocking notes left on the PR / task
- Smaller hardening items were recorded on the task for follow-up.

## Connections to Existing Knowledge
- The shared reference connector component encodes every field; hand-written copies of the same consent page should be grepped for the same sink pattern before being assumed clean.
- Review-protocol checks with the same shape: DEFENSIVE-NORMALIZER..., DOD-ASSERTS-PRE-EXISTING-PROTECTION, ORTHOGONAL-DEFERRED-DECISION (here the pre-existing finding was small and severe enough to fix in-PR rather than defer).

## Actionable Takeaways
- Reviewing any security fix: after confirming the fix, grep the same file/function for sibling sinks of the same input class (unencoded interpolation next to encoded fields is the tell: `HtmlEncode(x)` on some values, raw `{{y}}` on others).
- For hand-rolled HTML consent/login pages, add an encoding regression test AND a round-trip test (encoded value decodes back to the exact original), or the fix can silently break state/redirect_uri with `&`.
