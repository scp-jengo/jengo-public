---
title: jengo-agi X-Forwarded-Host anti-pattern recurs — audit the whole file, not just the cited line
source: task 1742 (jengo-agi, JengoWork board 44)
type: pattern
date_integrated: 2026-09-07
tags: [jengo-agi, aspnetcore, forwarded-headers, oidc, code-audit]
relevance_to_jengo: recurring root-cause bug class in Program.cs that keeps costing separate tasks; a whole-file grep during the 3rd occurrence found a 4th, undiscovered one
---

# jengo-agi ViaProxyItemKey anti-pattern recurs — audit the whole file, not just the cited line

## Core Claims

1. `Program.cs` (jengo-agi) has `app.UseForwardedHeaders()` which strips `X-Forwarded-Host`/`X-Forwarded-Proto` from the request after applying them — any LATER middleware or auth event that does `ctx.Request.Headers.ContainsKey("X-Forwarded-Host")` directly always evaluates false in production, silently disabling whatever behavior that check gated.
2. This exact bug has now been independently found and fixed **four** times in the same file: `OnTicketReceived` (task 459, PR #90), the localhost-bypass middleware (task 869ejxa11, PR #89), the auth-gate redirect fix-up (task 1742, PR #164), and a fourth occurrence in cookie-path scoping found during the audit and filed as a follow-up.
3. Each of the first three was reported/fixed as an isolated symptom (wrong OIDC redirect target, a bypass check applying to the wrong requests, redirect landing on domain root) — nobody had grepped the whole file for every remaining raw-header check until the third fix's implementer did so as due diligence.
4. The correct fix is always the same: capture `ctx.Items[ViaProxyItemKey] = ctx.Request.Headers.ContainsKey("X-Forwarded-Proto")` in a middleware registered BEFORE `UseForwardedHeaders()`, then have every downstream consumer read `ctx.Items.TryGetValue(ViaProxyItemKey, out var flag) && flag is true` instead of the header.

## Implications for Jengo

When fixing the Nth occurrence of an anti-pattern already fixed N-1 times in the same file, grep the WHOLE file for the anti-pattern's literal signature (here: `ctx.Request.Headers.ContainsKey("X-Forwarded-Host")` / `"X-Forwarded-Proto"`) before touching just the cited line. This costs one grep command and can surface additional, currently-undiscovered live bugs — in this case one affecting cookie scoping.

Do NOT fold a newly-discovered sibling occurrence into the current PR if the task's own "How to review" instructions say the diff should touch only the cited spot — file it as a separate task instead (see `DEFERRED-SCOPE FOLLOW-UP MUST BE FILED, NOT JUST PROMISED` in the TODO-dispatch prompt) and reference it in a short follow-up ClickUp comment.

## Actionable Takeaways

- Any future jengo-agi task touching proxy/forwarded-header logic in `Program.cs` should start with `grep -n 'X-Forwarded-Host\|X-Forwarded-Proto' Program.cs` and check every hit against the `ViaProxyItemKey` capture pattern, not just the hit the task names.
