---
title: JengoMail auth — only ONE explicit SignInAsync call exists; OIDC persistence flows through Challenge properties automatically
source: task 3190 (JengoWork board 37), 2026-09-14, PR #23 review
type: discovery
date_integrated: 2026-09-14
tags: [jengomail, auth, oidc, aspnetcore, cookie-authentication, review]
relevance_to_jengo: prevents a future reviewer from wrongly flagging "the second SignInAsync site was never fixed" as a CHANGES REQUESTED finding on this repo
---

# JengoMail's Program.cs has one explicit SignInAsync call, not two

## Core Claim

Task 3190's own Technical Notes said "Both SignInAsync sites (~L337, ~L340) need
IsPersistent=true" — but `JengoMail.Api/Program.cs` only ever contains ONE explicit
`ctx.SignInAsync(...)` call (the dev-bypass login endpoint). The OIDC sign-in path has no
custom `OnTicketReceived`/`OnTokenValidated` event override that manually re-signs-in — grepped
the whole file for `SignInAsync|OnTicketReceived|AuthenticationProperties`, only one call site
exists. The OIDC flow instead relies entirely on ASP.NET Core's own `RemoteAuthenticationHandler`
base implementation: `Results.Challenge(new AuthenticationProperties { IsPersistent = true, ... },
[OpenIdConnectDefaults.AuthenticationScheme])` stores those properties in the correlation cookie,
and once the OIDC callback succeeds, the framework's own internal sign-in (not visible as
application code) reuses that same `AuthenticationProperties` object for the final cookie
`SignInAsync` — so setting `IsPersistent = true` on the `Challenge` call alone is the complete,
correct fix for the OIDC path.

The task's technical notes were most likely written against stale line numbers from an earlier
version of the file (or generalized from a different project's pattern, e.g. one with a real
`OnTicketReceived` override) — either way, "two SignInAsync sites" doesn't describe this file's
actual shape.

## Verification

Confirmed via a real live curl round trip (not just static reading): logged in via dev-bypass
with `Auth:SessionExpireHours=0.01667` (~60s), observed a real `Expires` timestamp on the
`jengomail_session` cookie (not session-only), a call past the 50% sliding threshold renewed it
with a new later `Expires`, a follow-up call past the *original* 60s deadline still returned 200,
and a control run with zero keep-alive calls correctly 401'd at the same deadline. A Playwright
Chromium pass also confirmed clearing the cookie + triggering any `/api/*` call shows the login
screen (via `api.ts`'s single `handle()` choke point — every frontend API call routes through it,
there is no other `fetch(` call site in `frontend/src`).

## Actionable Takeaway
When reviewing a future JengoMail auth PR whose technical notes reference "the second
SignInAsync site" or similar, verify against the actual file first — this repo's OIDC path has
no manual second call site to find.
