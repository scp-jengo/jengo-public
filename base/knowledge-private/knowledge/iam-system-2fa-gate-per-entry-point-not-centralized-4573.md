---
title: An identity provider with no single 2FA choke point needs a per-entry-point gate check
source: JengoWork task 4573 refinement (Identity and Access Management System, 2026-09-30)
type: pattern
date_integrated: 2026-09-30
tags: [iam-system, 2fa, auth-bypass, refinement, security]
relevance_to_jengo: recurring audit checklist for any 2FA/auth task on an identity provider with several login methods
---

# 2FA enforcement is per-entry-point, not centralized

## Core Claims
1. When each login method (password, magic link, email OTP, SMS OTP, passkey, social/SSO) has its own controller or service method that can call a token-issuing path, there is no single "mint tokens" chokepoint that 2FA enforcement can be bolted onto once.
2. A 2FA fix scoped to "login" did not propagate to every other entry point: two paths minted tokens through their own code and never consulted the second-factor setting. It was found only because a reviewer re-audited every other controller instead of trusting the fix's own stated scope.
3. The working pattern is a shared "complete login" method that returns a "requires second factor" result; each entry point calls it and checks the result before returning tokens. New entry points should copy that shape instead of inventing their own token code.
4. A service that is architecturally isolated from the shared auth service (no dependency on it) will bypass the shared gate structurally, not by oversight.

## Implications
- For any auth-bypass or 2FA-enforcement task, grep for every place a token is minted (including duplicated token-generation code) and check each one individually against the second-factor setting.
- The same shape appeared for lockout: a separate verification endpoint needed its own lockout check because the logic lived in one method, not a shared place. Assume nothing is centralized until proven.
- Standing checklist: password login, magic link, email OTP, SMS OTP, passkey, social/SSO, and any admin impersonation feature are each independent 2FA-bypass surfaces.

## Connections
- Sibling pattern in another repo: `a client-i18n-followup-chain-shared-block-at-scope-boundary-869ek3x2t.md`.
- `predecessor-merged-but-scope-already-shipped-by-unlinked-followup-869er68p5.md`: same family of "check the whole surface, not just the named file."
