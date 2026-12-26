---
title: A shared post-login navigation helper protects only the call sites that use it — audit every sign-in completion handler, not just the ones the bug report names
source: iam-system task 869ec262y, PR #79
type: pattern
date_integrated: 2026-07-31
tags: [oidc, returnUrl, open-redirect, react, auth, multi-method-login, iam-system]
relevance_to_jengo: any multi-method login page (password/magic-link/SMS/social/2FA) Jengo builds or maintains — the same shape (N sign-in completion handlers, one shared post-login helper, and one silently unwired call site) recurs whenever a login form grows methods incrementally
---

# A shared post-login navigation helper protects only the call sites that use it

## Core Claims

1. When a login page grows multiple sign-in methods over time (password, then magic link, then SMS, each added in a separate PR), a `navigateAfterLogin()`-style helper introduced for one method's PR does not automatically apply to methods added earlier or later unless every handler is explicitly re-wired to call it. Grep for the helper's call sites, not just its definition, before believing "the fix already covers this."
2. The bug can compound silently: a handler that bypasses the shared navigation helper (`navigate('/dashboard')` hardcoded) often also bypasses the shared **auth-state-setting** call (`setCurrentUser(...)`) that sits right next to it in the sibling handlers, because both were added in the same PR that this handler predates. Fixing only the navigation half still leaves the user bounced back to `/login` by a `ProtectedRoute`-style guard, because the SPA's `isAuthenticated` state was never actually set — only `localStorage`'s access token was.
3. A ticket phrased as "cover all N login methods" can be structurally lying about scope: N-1 of the methods complete sign-in entirely within the page's own event handlers (fixable by wiring the shared helper), but one method (magic link, here) only *requests* something on this page — the actual sign-in completion happens on a **separate page load** days later, in a browser session that may not even be the same tab, triggered by a link embedded in an email. If that separate page/route doesn't exist yet, "cover magic link" is not a returnUrl bug at all — it's a missing feature, an order of magnitude bigger, and building it inside a "fix returnUrl" PR is scope creep that makes the diff unreviewable. Detect this before writing code: grep the router config for a route matching the emailed link's path (`grep -rn "'{token-query-param}'" — usually not found; instead check the backend's own URL-generation code, e.g. `{baseUrl}/auth/magic-link?token=...`, and confirm a matching frontend `Route` exists for that exact path).
4. The open-redirect guard the ticket asks for ("starts with `/`, no `//` or absolute URL") should be applied **once**, at the single point the untrusted value is read from the query string — not re-implemented at every call site that later consumes it. Sanitizing at the source makes every downstream consumer safe by construction and is trivially unit-testable in isolation from the rest of the component.

## Key Concepts

- **Shared post-login helper drift**: a helper function meant to be the single source of truth for "what happens after any sign-in method succeeds" only stays a single source of truth if every handler that completes a sign-in is wired to call it. Each new login method PR is a fresh opportunity for one handler to be written by copy-pasting an OLDER, pre-helper handler instead of the current pattern.
- **On-page vs. off-page sign-in completion**: password/step-up-code/2FA-code/SMS-code all complete authentication via a form submit handled by the same component instance that has the `returnUrl` from the current page's query string in scope. Magic link (and, structurally identically, a "click this link in the 2FA email to sign in automatically" flow) completes authentication on a **different** page load, driven by a token embedded in a URL the backend generated in a completely different request — the component in scope when the token is emailed has no relationship to the component in scope when the link is clicked.

## Architecture / Mechanism

In `iam-system`'s `admin-ui/src/pages/auth/LoginPage.tsx`, PR #74 introduced `navigateAfterLogin()`:
```ts
const navigateAfterLogin = () => {
  if (returnUrl.startsWith('/connect/') || returnUrl.startsWith('/auth/connect/')) {
    const fullUrl = returnUrl.startsWith('/auth/') ? returnUrl : '/auth' + returnUrl;
    window.location.href = fullUrl; // full-page nav so the OIDC endpoint sees the session cookie
  } else {
    navigate(returnUrl);
  }
};
```
and wired it into `handlePasswordLogin`, `handleStepUpVerify`, and `handleTwoFactorVerify` — each of those three also calls `setCurrentUser(response.user)` immediately before it. `handleSmsOtpVerify`, however, predates none of this (it's an older handler) and still read:
```ts
if (response.data.accessToken) localStorage.setItem('accessToken', response.data.accessToken);
navigate('/dashboard');
```
— no `setCurrentUser`, no `navigateAfterLogin`. The fix (PR #79) made it match the other three exactly. The open-redirect guard was added as a standalone module (`admin-ui/src/pages/auth/returnUrl.ts`, `sanitizeReturnUrl()`) applied once where `returnUrl` is derived from `useSearchParams()`, rather than inside `navigateAfterLogin` or at each handler.

Investigating "cover magic link" turned up that the emailed link pointed at a path for which the frontend router had no matching route at that time. That is unrelated to returnUrl and was filed as a separate follow-up instead of being built inside this PR.

## Implications for Jengo

- When a task says "fix X for all N methods of a multi-method login/signup/checkout page," the first move is not to write the fix N times — it's to grep for the ONE shared post-completion helper (if one exists) and confirm each method's handler actually calls it. The fix is usually "wire up the one handler that doesn't," not "write N new implementations."
- When a handler bypasses a shared post-action helper, check what ELSE lives next to that helper call in the sibling handlers (auth-state setters, telemetry, cache invalidation) — the missing helper call is often accompanied by a missing sibling call that causes a second, compounding bug.
- Before treating "cover method M" as in-scope for a narrow bug-fix ticket, verify M actually completes its action within the same component/request the bug report is about. If M's completion happens on a different page load driven by an out-of-band channel (email, SMS deep link, webhook callback), check whether the consuming route/page exists at all — if it doesn't, that's a separate, larger, feature-shaped gap; file it as a follow-up rather than absorbing it into the current PR's diff.
- For UI navigation/redirect fixes, prefer a component-level render test (RTL + jsdom, mocking only the network boundary) over a pure-function unit test alone — it exercises the real event handlers and the real helper wiring, which is exactly the class of bug (a handler silently not calling the helper) that a pure-function test of the helper itself cannot catch.

## Connections to Existing Knowledge

- [[oidc-post-login-redirect-prefix-normalization-via-onticketreceived]] — the other hop of the exact same end-to-end flow, fixed the same day (jengo-agi task 869ec262t, PR #55, sequential ClickUp ID to this task's 869ec262y). That doc covers the CLIENT APP's OIDC callback → app-prefix redirect normalization (`OnTicketReceived`); this doc covers the IAM AUTH SERVER's login page → resume-the-authorize-request hop. Together they closed the full loop: client app redirects to IAM login with `returnUrl=/connect/authorize?...` → IAM login now actually honors it for every method that can → OIDC completes → client app's `OnTicketReceived` normalizes the final redirect back into the app's own prefix.

## Actionable Takeaways

- Grep call sites of a shared post-login/post-action helper before assuming a fix already covers every code path that logically should use it.
- When fixing one handler's missing helper call, check the sibling handlers for what ELSE is bundled with that call (state setters especially) — don't just copy the one line the bug report is about.
- Structurally distinguish "apply the same fix to method M" from "method M doesn't even have the infrastructure to need this fix yet" before scoping a PR — the latter is a follow-up ticket, not an in-PR expansion.
