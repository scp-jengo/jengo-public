---
title: OIDC post-login redirect must be normalized once, authoritatively, via OnTicketReceived — not patched at each challenge entry point
source: jengo-agi task 869ec262t, PR #55
type: pattern
date_integrated: 2026-07-31
tags: [oidc, iis, reverse-proxy, asp-net-core, redirect, prefix-strip, jengo-agi]
relevance_to_jengo: jengo-agi (and any other .NET app Jengo builds/maintains behind an IIS ARR reverse proxy that strips a path prefix) needs this exact pattern whenever it adds OIDC auth
---

# OIDC post-login redirect must be normalized once, authoritatively, via OnTicketReceived

## Core Claims

1. When an app is reverse-proxied behind a path prefix that the proxy strips before forwarding (e.g. IIS ARR routing `https://host/jengo-agi/*` to a local backend port with the `/jengo-agi` segment removed), the app's own view of "the current path" is always unprefixed — every `AuthenticationProperties.RedirectUri` captured at challenge time is relative to the unprefixed app, not the public URL.
2. Patching the RedirectUri only at the specific code path that happens to trigger most often (e.g. one auth-gate middleware's default-path case) is a partial fix: it misses every OTHER code path that can also issue a challenge (`/api/auth/login?returnUrl=`, a properties object reset by a correlation-cookie failure, a future call site nobody thought of yet).
3. The robust fix is a single, terminal, entry-point-agnostic normalization: `OpenIdConnectOptions.Events.OnTicketReceived` fires once, right before the browser is redirected back after a successful login, regardless of which code path started the challenge. Rewriting `ctx.Properties.RedirectUri` there is authoritative — every entry point funnels through it.
4. A prefix-only fix (rewriting `"/"` → `"/jengo-agi"`) without normalizing to a canonical trailing-slash form is still fragile — verify what a bare, slash-less redirect target actually resolves to under the specific reverse-proxy setup before assuming it's equivalent to the trailing-slash form.

## Key Concepts

- **Prefix-strip reverse proxy**: a proxy layer (IIS ARR here) that removes a path segment before forwarding, so the backend app never sees it. The app must reconstruct/re-add the prefix any time it needs to produce a URL that a *browser* (outside the proxy) will follow — internal `PathBase` tricks only help for requests the proxy itself forwards, not for a bare `Location:` redirect header the app writes without going through the strip logic again.
- **OnTicketReceived**: an `OpenIdConnectEvents` hook that runs after the identity provider's response has been validated and a ticket constructed, but before the final redirect to `Properties.RedirectUri` is issued. It is the last point in the pipeline where every login — no matter how it started — passes through the same code.

## Architecture / Mechanism

In `jengo-agi/Program.cs`, a prior fix (commit dc81891, 2026-07-09) patched only the manual auth-gate middleware's redirect-target computation:
```csharp
var redirectUri = ctx.Request.PathBase.HasValue ? ... : ctx.Request.Path.Value ?? "/";
if (redirectUri == "/" && ctx.Request.Headers.ContainsKey("X-Forwarded-Host"))
    redirectUri = "/jengo-agi";  // note: no trailing slash
```
This is correct as far as it goes, but it is scoped to exactly one entry point and one input shape (`"/"` exactly). Task 869ec262t reported the bug still reproducing live on 2026-07-31 — three weeks after that fix had already been deployed (confirmed via the live self-deploy state file matching the develop HEAD that contains it) — meaning the narrow patch was not the whole story.

The fix in PR #55 adds, on the OIDC handler itself:
```csharp
options.Events.OnTicketReceived = ctx =>
{
    if (ctx.Properties != null && ctx.Request.Headers.ContainsKey("X-Forwarded-Host"))
    {
        const string prefix = "/jengo-agi";
        var path = string.IsNullOrEmpty(ctx.Properties.RedirectUri) ? "/" : ctx.Properties.RedirectUri;
        if (path.Equals(prefix, StringComparison.OrdinalIgnoreCase)) path = "/";
        else if (path.StartsWith(prefix + "/", StringComparison.OrdinalIgnoreCase)) path = path.Substring(prefix.Length);
        else if (!path.StartsWith("/", StringComparison.Ordinal)) path = "/" + path;
        ctx.Properties.RedirectUri = prefix + path;
    }
    return Task.CompletedTask;
};
```
This idempotently normalizes ANY input (null, `"/"`, bare `"/jengo-agi"`, an already-correct `"/jengo-agi/..."`, an unprefixed path, a differently-cased prefix) to a canonical `/jengo-agi/`-rooted result — always with the trailing slash, always regardless of which entry point set the original value.

## Investigation note — don't trust a static web.config read for live IIS ARR routing behavior

While diagnosing this bug, reading the target site's `web.config` suggested `/jengo-agi/*` should be caught by a generic `^jengo(.*)` rewrite rule and routed to an unrelated Node app — which would have been a completely different bug (wrong backend, not a wrong path). Empirical `curl` testing against the live domain showed this was NOT what actually happens: `/jengo-agi/*` correctly reaches the real jengo-agi backend directly. The exact routing mechanism was never fully resolved (candidate explanations: IIS config inheritance from a parent `C:\inetpub\wwwroot\web.config`, ARR-level config not visible in either site's web.config, or module-ordering nuances) — but it didn't matter for this task, because the actual defect was entirely at the application layer (the redirect-target computation), not the routing layer. **Always verify IIS/ARR routing behavior empirically (`curl -I` against the real domain, compare `/path` vs `/path/`) rather than trusting a regex read of one web.config file** — nested IIS sites can inherit rules from ancestor directories, and a single site's web.config is not guaranteed to be the complete picture.

## Implications for Jengo

- Any future OIDC integration behind a prefix-stripping reverse proxy (this exact IIS ARR setup is shared by jengo-agi on more than one public domain, per this task's own description) should default to an `OnTicketReceived` normalizer from the start, not an ad-hoc default-path patch discovered after a bug report.
- When a "this was already fixed weeks ago" commit exists but the bug still reproduces, check whether the existing fix covers ALL entry points and ALL input shapes (including the exact string form — trailing slash, casing) before assuming the report is stale or duplicate.
- When two ClickUp tasks are flagged as touching "the same middleware region" (as 869ec262t and 869ec23dj were), check the actual diff regions before assuming a merge conflict is likely — they can be textually disjoint edits to the same file.

## Connections to Existing Knowledge

- [[jengoagi-deploy-drift-gap]] — ruled out as the cause here (confirmed live deployed commit sha matched develop HEAD, which already contained the partial fix), but is always worth checking first whenever "this was already fixed" doesn't match live behavior.
- Sibling fix in the same file: jengo-agi task 869ec23dj / PR #56 — manual auth-gate middleware hardening against correlation/nonce cookie pile-up (`HTTP 400 Request Too Long`), a related but separate symptom of the same broader "auth pipeline behind IIS" surface.
- [[login-page-shared-post-login-helper-silently-bypassed-call-site]] — the other hop of this same end-to-end flow, fixed the same day (iam-system task 869ec262y, PR #79, sequential ClickUp ID to this task's 869ec262t). That doc covers the IAM AUTH SERVER's login page failing to resume the OIDC authorize request after sign-in; this doc covers the CLIENT APP's side of the same round trip.

## Update — review session, 2026-07-31 (PR #55 merge)

By the time PR #55 (this doc's subject) reached review, sibling PR #56 (task 869ec23dj) had
already merged to `develop`. Line 60's claim held for `Program.cs` itself — a real test-merge
showed the two PRs' `Program.cs` edits (the `AddOpenIdConnect` options block vs. the manual
auth-gate middleware further down) combine with zero conflict, and the resulting file builds
clean with both fixes present and composing correctly (the pre-existing bare `"/jengo-agi"`
challenge-time default from PR #56's carried-forward code feeds straight into PR #55's
`OnTicketReceived` normalizer, which correctly adds the missing trailing slash).

But GitHub still reported `mergeable: CONFLICTING` — the conflict was in `AGENT_PROGRESS.md`,
where both PRs appended a dated entry to the same tail of the file. This is the ordinary
append-only-log conflict class (see the review protocol's merge-conflict auto-resolve rules):
mechanical, resolved by keeping both entries, verified via a fresh clone + local merge + build,
then pushed with `--force-with-lease` and merged. Two same-day sibling PRs editing the same
shared progress-log file is enough by itself to produce a flagged conflict even when the actual
code changes are fully disjoint — don't read "no textual overlap expected" (as this PR's own
description said) as "no conflict will be flagged."

## Actionable Takeaways

- Prefer a single terminal normalization point (`OnTicketReceived`) over patching every challenge call site individually for any redirect-target-under-a-stripped-prefix problem.
- Always include a trailing-slash / already-correct / differently-cased test case set when validating this class of fix — the narrow prior fix's exact miss was the trailing slash.
- Verify reverse-proxy routing claims empirically before spending time reasoning about `web.config` regex rules in the abstract.
