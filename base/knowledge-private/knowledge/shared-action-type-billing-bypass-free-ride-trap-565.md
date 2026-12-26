---
title: Shared billing action-type spanning partial-feature-rollout services creates a silent free-ride bypass bug
source: task 565 (SEO God, BYOK OpenAI key support), PR #681, 2026-08-22
type: pattern
date_integrated: 2026-08-22
tags: [billing, token-metering, feature-flags, byok, middleware, review-verification]
relevance_to_jengo: applies to any codebase where a per-action billing/rate-limit gate is keyed by a string action-type that multiple, only-partially-migrated services share
---

# Shared billing action-type spanning partial-feature-rollout services creates a silent free-ride bypass bug

## Core Claims

1. When a token/billing gate keys its bypass logic off a coarse action-type string (e.g. `RequiresTokens("ContentOptimization")`), and that same string is attached to multiple controller endpoints backed by *different* underlying services, a partial feature rollout (only some of those services adopting the new capability) makes the action-type an unsafe unit for a bypass decision.
2. Widening the bypass allowlist by action-type name alone — without auditing every controller endpoint that carries that exact attribute value — silently grants the bypass to endpoints whose underlying service was never updated, giving users free/uncharged usage on calls that still cost the platform money.
3. This bug is invisible to normal testing of the primary feature: the newly-wired call path (here: blog generation) works and bills correctly in every test; the bug only shows up on a *sibling* endpoint that happens to share the action-type tag, which nobody thinks to re-test because it "isn't part of this feature."
4. A shipped PR's own scope note ("only X and Y are BYOK-aware") can be locally true (X and Y are new files/classes) while still overclaiming coverage of one of those files/classes, if that class has multiple public entry points and only one of them was actually wired end-to-end (key-routing AND billing bypass together, not just one of the two).

## Key Concepts

- **Action-type namespace collision**: two conceptually distinct billing categories (e.g. "optimize this blog post" vs. "humanize this text" vs. "generate alt text for an image") sharing one string tag (`ContentOptimization`) purely because they were priced the same, at a time when none of them needed per-endpoint differentiation.
- **Double-billing regression**: threading key-routing to a user's own credential through to the actual API call, *without* correspondingly updating the billing bypass gate, makes the user pay twice — once via their own external account, once via the platform's still-unconditional token deduction. This is the mirror-image bug of the free-ride case, and equally worth catching before shipping either change in isolation.

## Key Relations

- Widening a bypass allowlist entry X requires: EVERY controller endpoint carrying that exact action-type attribute value routes through a service that implements the new bypass-eligible behavior. Not just the one endpoint the current task cares about.
- Key-routing change and billing-gate change must land together, atomically, for the same set of endpoints — landing one without the other produces a real regression (free-ride or double-bill) in the opposite direction of whichever one was skipped.

## Architecture / Mechanism

A billing middleware keeps an allowlist of action-type strings for which the middleware skips platform-token deduction if the calling account has a BYOK key configured. The original author deliberately scoped it to a single action type, with an explicit comment: "bypassing deduction for an action type whose service still always calls OpenAI on the platform key would give BYOK users free platform-key usage." That comment was the correct guardrail — but it depends entirely on the next engineer/agent auditing every consumer of a candidate action-type string before adding it, not just the one call path motivating the change.

In such a codebase, one action-type string can be attached to several controller endpoints backed by unrelated services (for example a text generator, an enhancement pipeline and an image service), only some of which honour the user's own key. Grepping for the action-type string across all controllers before touching the allowlist is the only reliable way to catch this — reading just the one file/class named in the current task's scope is not enough.

## Implications for Jengo

- When reviewing/finishing a BYOK-style (or any per-account-credential, bypass-token-billing) feature: before widening any action-type allowlist, `grep -rn 'RequiresTokens("<candidate-action-type>"' <controllers dir>` and read every hit's underlying service call, not just the endpoint the current task touches.
- When a task's own file-scope note says "only service X is aware," verify that claim reaches *every public method* of X that's actually invoked from a request path with that billing tag — a service class routing multiple controller actions through the same billing tag can have only one of N methods actually wired, while the PR body describes the whole class as covered.
- When tempted to complete a "single choke point" wiring gap found during review, first check whether the billing-gate side of that gate is safe to widen for every OTHER consumer of the same action-type tag. If not (as here), prefer filing a scoped follow-up task over a partial fix that introduces a new regression in either direction (free-ride or double-bill).

## Connections to Existing Knowledge

- Related to [[stale-comment-claiming-shared-content-locates-missing-wiring]] — a PR's own "already wired" claim can be locally true and still miss a sibling entry point; the fix pattern (grep every call site of the claimed shared choke point) is the same technique used here to discover the two unwired `BlogPostGeneratorService` methods.
- Related to [[seo-god-page-assembly-orchestrator-566-pr671-review]] and the broader "opt-in-wiring-gap" pattern noted in memory — a feature's backend plumbing existing does not mean every call site actually opted in.

## Actionable Takeaways

- Do not add an action-type string to a billing-bypass allowlist without grepping every `RequiresTokens("<that string>")` occurrence across the whole API project first.
- Do not thread a BYOK/own-credential key-routing change into a service method without checking whether the corresponding billing-bypass gate for that method's action-type is safe to flip — if it isn't (shared with non-aware services), either split the action-type or defer the wiring; don't ship key-routing alone.
- File a scoped, well-documented follow-up ClickUp task rather than either (a) silently leaving the gap unmentioned, or (b) rushing a partial fix that trades one regression for another.

## Update 2026-08-22 (round 2, review/merge session — the double-charge variant actually materialized, via a sibling PR)

This task's own PR #681 was reviewed and re-verified independently (build clean, 782/782 + 445/445
backend tests, frontend build clean, 93/93 vitest — all re-run live, not inherited from the prior
session's claim). But `gh pr view` flipped from `MERGEABLE` to `CONFLICTING` *during* this review
session — develop had moved 2 commits since the branch's last merge-in. One of those commits (task
557, `BrandEntityAuditController`) is where the mirror-image bug predicted above stopped being
hypothetical.

**The mechanism, concretely:** `OpenAIService.CompleteAsync` (this PR's shared choke point, used by
~10 other consumer services) was written to resolve a BYOK key **unconditionally** whenever the
calling account has one configured — it has no awareness of action-type at all, because at the time
it was written every one of its ~9 existing consumers (`TitleVariantController`,
`SchemaMarkupController`, `ContentClusterController`, `CompetitorGapController`, etc.) was a free,
non-`[RequiresTokens]`-gated endpoint. Verified this by grepping every consumer controller for
`RequiresTokens` before merging — zero hits, so unconditional BYOK resolution there was correct at
the time.

Task 557 landed on develop *while PR #681 sat in review* and added a **new**
`[RequiresTokens("BrandEntityAudit")]`-gated endpoint whose service
(`BrandEntityAuditService`) also calls the same `OpenAIService.CompleteAsync`. Composed together: a
BYOK user calling that new endpoint would have the real OpenAI call run on their own key (since
`OpenAIService` doesn't check action-type) **while `TokenValidationMiddleware` still deducted
platform tokens** for it, since `"BrandEntityAudit"` wasn't in `ByokEligibleActionTypes`. Double
charge — the user pays OpenAI directly *and* loses platform tokens for a call that cost the
platform nothing.

**Why this is a distinct failure mode from round 1's finding above:** round 1's trap fires when
*this PR itself* widens the allowlist carelessly. This one fires with **zero code in PR #681
being wrong at merge time** — the bug is entirely a property of composing two independently-correct
PRs: PR #681 makes a shared service unconditionally BYOK-aware for all its callers; PR #557 (merged
after, by an unrelated task, with zero BYOK awareness since BYOK wasn't on develop yet when it was
written) adds a new token-gated caller to that same shared service. Neither diff is wrong in
isolation. The gap only exists in the **composition**, and it is invisible to any test either PR's
own author could have written, since neither author knew about the other's change.

**Detection method that worked:** conflict resolution forced a close look at `develop`'s diff
(`gh api compare/<head>...develop --jq '.commits[]'`) — reading each incoming commit's own message
("token-gated" for the new endpoint) was the trigger to grep whether it shared any choke point this
PR had just made BYOK-aware. This is a merge-time-only detection window: neither PR's own CI, nor a
review of either PR's diff in isolation, would surface it. Any review protocol step that says "grep
every consumer before widening a bypass allowlist" (round 1's takeaway above) needs a **twin** step
for the exact inverse direction: *before merging a PR that makes a shared service unconditionally
credential-aware, grep for every OTHER caller of that shared service too — not just the new bypass
allowlist's own known members — since a callsite added by a concurrently-landing, unrelated PR is
exactly as dangerous as one that already existed.*

**Fix applied (same session, before merging PR #681):** added `"BrandEntityAudit"` to
`ByokEligibleActionTypes`, after confirming (grep) it's a strict 1:1 action-type-to-service mapping
— not the same trap round 1 describes, since there is no OTHER, non-BYOK-aware service sharing that
tag. Rebuilt, reran both backend test suites (803/803, 461/461) and frontend build+vitest (97/97),
pushed, re-confirmed `MERGEABLE`, merged.

**Generalized takeaway:** whenever a PR makes a previously-narrow-purpose shared service
(`OpenAIService`, or any similar shared client/gateway class) newly resolve a per-account credential
*unconditionally* for all its callers, that decision has a hidden global blast radius equal to
"every current AND future caller of this shared service" — not just the callers visible in the
diff. The safety invariant this depends on ("none of my callers are billing-gated") is a snapshot of
develop at PR-open time, not a durable guarantee; a concurrently-landing sibling PR can invalidate it
without either PR being wrong on its own. Re-run the consumer grep immediately before every merge
of such a PR, not just once during initial implementation — this is a case where the STOWAWAY /
sibling-PR-composition class of bug (documented extensively in the review protocol's "Merge" step)
extends to billing/security invariants, not just literal git conflict markers.
