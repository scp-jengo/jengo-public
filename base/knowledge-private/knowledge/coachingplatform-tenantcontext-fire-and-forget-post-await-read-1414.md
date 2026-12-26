---
title: coachingplatform EmailService reads TenantContext.EffectiveSlug in a post-await continuation reached by one fire-and-forget call site
source: task 1414, PR #43 (<github-org>/coachingplatform), review session 2026-09-04
type: pattern
date_integrated: 2026-09-04
tags: [coachingplatform, tenant-context, fire-and-forget, async, review-checklist, adjacent-fix-regression]
relevance_to_jengo: codebase-specific instance of the general ADJACENT-FIX-REGRESSION CHECK (Jengo's own review checklist) — a concrete example of a documented in-repo anti-pattern being reintroduced by new code that cited a *different* precedent as its safety justification, and the citation turned out to only cover the awaited call sites.
---

# coachingplatform: TenantContext read after an unawaited `await` boundary

## Core claim

`Coach.Api.Services.TenantContext.EffectiveSlug` is request-scoped: it resolves via
`IHttpContextAccessor.HttpContext?.User.FindFirst("tenant")` (see `TenantContext.cs`). This
codebase already has a documented, explicit rule against reading it from background/
post-request code — a comment on `GesprekService.VerversGeheugenAchtergrond` (task 919)
says outright: *"`tenant.EffectiveSlug` moet SYNCHROON gelezen worden ... de
achtergrondtaak zelf mag geen TenantContext gebruiken, die is request-scoped en dus weg
zodra de request klaar is."* That method captures the slug into a local variable
*before* starting `Task.Run(...)`, specifically to sidestep this.

PR #43 (task 1414, mail-observability) added new reads of `tenant.EffectiveSlug` inside
`EmailService.Verstuur`'s post-`await VerstuurTransport(...)` continuation (for logging)
and inside the new `RegistreerPoging` helper it calls (to pick which tenant's SQLite DB to
write the `MailLog` row into). The PR's own code comment justifies this by citing a
*different*, safe precedent: `LlmService.RegistreerFout`. That precedent is only safe
because every one of its 6 call sites is `await`ed all the way up to the request handler —
`RegistreerFout` never runs past the point where the request has already returned. Grepping
confirmed this directly (`grep -rn RegistreerFout` → 6 hits, all `await RegistreerFout(...)`).

`EmailService.Verstuur` has 10 call sites; 9 are `await`ed. The 10th
(`SignupEndpoints.cs`, the post-signup welcome mail) is fire-and-forget:
`_ = emailDienst.Verstuur(coach.Email, ..., type: "signup-welkom", ...)`. For that one
call site, the endpoint handler returns (and the HTTP response is sent) before
`VerstuurTransport`'s SMTP/SendGrid I/O completes, so the logging + `RegistreerPoging`
code runs in a continuation *after* the request has already finished — reading
`tenant.EffectiveSlug` in exactly the situation `GesprekService.cs`'s comment warns about.

## Why it wasn't a blocking finding here

The PR's own description explicitly discloses the resulting behavior as a known
limitation (the fire-and-forget mail is logged with a fallback context, since the mail is
sent before the new tenant's context exists). Worst case is a log row with imprecise
attribution for exactly one, non-critical mail type (a welcome email, not the invitation
flow that was the original bug and this task's actual trigger). Reviewed as: real,
narrow, already self-disclosed, non-blocking — approved and merged with the caveat named
in the ClickUp comment rather than routed to CHANGES REQUESTED.

## Reusable check

When reviewing any future coachingplatform PR that adds logic reading `TenantContext`
(directly, or via a helper) inside an async method: grep every call site of that method
for a fire-and-forget (`_ = ...` or unawaited) invocation. A cited "matches the existing
pattern in `LlmService.RegistreerFout`" justification is only as strong as whether *every*
call site of the NEW code is awaited the same way every call site of the OLD precedent is
— check that directly, don't infer it from the precedent's name alone. This is a
codebase-specific instance of the review checklist's general
ADJACENT-FIX-REGRESSION CHECK (`git blame` around a warning comment; new code a few lines
away can violate the exact thing the comment exists to prevent).

## Fix direction (if ever revisited)

Capture `tenant.EffectiveSlug` into a local variable synchronously, before the first
`await` in `Verstuur`, and thread that local through to `RegistreerPoging` as a parameter
instead of re-reading `tenant.EffectiveSlug` from inside the post-await continuation —
mirrors `GesprekService.VerversGeheugenAchtergrond`'s own existing fix for the identical
class of bug in the same file family.
