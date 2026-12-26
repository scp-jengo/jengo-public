---
title: seo-god — a naive `\[Authorize\]` grep false-negatives on controllers using the fully-qualified attribute name
source: task 1113 (JengoWork board 5), 2026-08-31, PR #807 review
type: discovery
date_integrated: 2026-08-31
tags: [seo-god, security-review, dotnet, authorization, verification-pitfall]
relevance_to_jengo: could cause a future security-audit re-verification to wrongly report a controller as unprotected
---

# seo-god — `[Authorize]` grep false-negative from fully-qualified attribute names

## Core Claim

While independently re-verifying the jul-2026 security audit's "7 controllers zonder
[Authorize]" finding (task 1113), a first-pass grep for the literal string `\[Authorize\]`
across `backend/SEOGod.API/Controllers/*.cs` reported `CoreWebVitalsController.cs`,
`FaqsController.cs`, `JobsController.cs`, `PageAdvisorController.cs`, `UrlsController.cs`,
and `WorkflowController.cs` as having **no** `[Authorize]` attribute at all — which would
have meant the jul-2026 fix (commit `3b8792ee`) had regressed. It had not: these six files
all use the fully-qualified attribute form `[Microsoft.AspNetCore.Authorization.Authorize]`
instead of the short `[Authorize]` form other controllers in the same repo use — both compile
to the identical `AuthorizeAttribute`, but a grep anchored on the short literal misses the
long form entirely.

## Why it matters

A security-audit-style review that greps for a security attribute's literal bracket syntax
(`[Authorize]`, `[AllowAnonymous]`, `[Authorize(Roles = ...)]`) rather than the attribute
*type name* can produce a false "missing protection" verdict on any file using the
fully-qualified form — easy to hit in exactly the reviews (security re-verification, "did
[Authorize] regress") where a false negative is most costly (it reads as a real regression,
not a tooling gap). Re-run the grep against just `Authorize` (no brackets) to catch both
forms, then re-check the specific match to confirm it's the attribute and not prose/a
different symbol.

## Actionable takeaway

When grepping any `.cs` file for a security attribute, search the attribute's bare name
(`Authorize`, not `\[Authorize\]`) unless you've confirmed the codebase only ever uses the
short `using`-imported form. This surfaced on seo-god specifically because commit `3b8792ee`
(2026-07-05, the original audit-fix commit) happened to write several of its eight new
`[Authorize]` additions in the fully-qualified form — worth assuming other controllers added
in that same commit/style could do the same on a future pass.

## Connections
- Session also independently re-confirmed (build clean, 1015/1015 tests, live code read) that
  every other jul-2026 audit finding was already resolved on develop before this task started;
  the only genuinely open gap was one payment-completion action that lacked a role restriction,
  fixed in PR #807 (restricted to the admin role, matching the convention used elsewhere in
  the same controller).
