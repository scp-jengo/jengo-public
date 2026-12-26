---
title: Regression Escalation (SEO God task 913) — escalate through existing alert infra, verify tabbed UI by interacting not just screenshotting
source: SEO God task 913, PR #755
type: pattern
date_integrated: 2026-08-29
tags: [seo-god, notification-infra, reuse-over-new-infra, playwright-verification, ef-core-testing]
relevance_to_jengo: reusable pattern for "should I build a new notification/escalation
  channel or extend an existing one", and a concrete fix for a Playwright-verification
  false-negative on tabbed/conditional UI
---

# Regression Escalation: escalate through existing alert infra, not a new one

## Core Claims

1. When a feature request asks for "escalate to a human" and the codebase already has ANY
   throttled, per-recipient-configured notification pipeline (even one scoped to a narrower
   original purpose), extending that pipeline is almost always better than building a parallel
   one — even if the domain names don't quite match.
2. A live Playwright check against a tabbed/conditional-render page can produce a false
   negative ("badge not found") purely because the default-active tab doesn't contain the
   changed content — the fix is to interact (click the right tab) before asserting, not to
   conclude the check is infeasible.
3. EF Core's automatic navigation-property fixup populates a tracked entity's navigation
   properties (e.g. `AuditRun.Website`) from OTHER tracked entities in the same DbContext
   even without an explicit `.Include()` — as long as both entities are tracked in the same
   context and the FK matches. This means in-memory-DB unit tests don't need to manually wire
   navigation properties the production code path would normally get via `.Include()`.

## Key Concepts

- **Escalation vs. monitoring**: a "monitor/detect" feature (task 861: flag a regression on
  the dashboard) is not the same as an "escalate" feature (task 913: make sure a human who
  isn't looking at the dashboard finds out). The distinguishing test: does the signal reach
  someone who wasn't already watching?
- **VelocityAlertService reuse**: SEO God already had `IVelocityAlertService` — a throttled,
  per-website-configured (`WebsiteAlertSettings.EmailRecipients`), Slack+email fan-out
  pipeline, originally built for 5 "velocity gate" triggers (Step 16 spec: sprint cap,
  cooldown abuse, low indexation, drift blocked, phase regression). Task 913 needed
  "escalate a chronic technical-audit regression to a named owner" — a different domain
  (technical audit vs. content velocity) but an identical delivery-mechanism need
  (throttled, per-website, Slack+email). Added a 6th `VelocityTrigger.ChronicRegression`
  and a `RaiseChronicRegressionAsync` convenience method following the exact shape of the
  existing `RaisePhaseRegressionAsync` (itself already a precedent for "a regression
  detector in an unrelated service raising alerts through this same shared pipeline" —
  `VelocityPhaseAlertService` does exactly this for Step 14 phase regressions).

## Key Relations

- Existing-throttled-notification-pipeline + new-trigger-type > new-parallel-pipeline, when
  the delivery mechanism (who gets notified, how, how often) is the same shape even if the
  domain differs.
- Default-active-tab-on-page-load causing a Playwright false-negative → interact (click the
  tab containing the changed content) before asserting/screenshotting, not "browser
  verification infeasible for this page".
- EF Core same-DbContext tracked-entity navigation fixup → in-memory-DB test seeding doesn't
  need manual navigation-property wiring for FKs that already resolve to a tracked entity.

## Architecture / Mechanism

`FixVerificationService.DetectRegressionsAsync` (task 861) computes an all-time
`RegressionCount`/`IsChronicRegression` per (Category,Title,PageUrl) check identity, carried
forward from the prior occurrence's own count. When a regression reappears within a 14-day
window of its last confirmed fix (a proxy for "the task that fixed this was likely marked
done recently" since SEO God has no direct link to the external tracker task), it calls
`IVelocityAlertService.RaiseChronicRegressionAsync`, which builds a `VelocityAlertEvent` with
`Trigger: ChronicRegression` and routes through the existing `VelocityAlertService.RaiseAsync`
→ throttle → Slack/email sink fan-out, identical to every other velocity-gate trigger.

## Implications for Jengo

When implementing a "notify/escalate to a human" feature request in ANY codebase, before
writing a new HTTP client / SMTP call / webhook integration: grep for any existing
alert/notification service first (search for throttle, sink, webhook, SMTP, "Alert" class
names). If one exists with a matching delivery shape, extend its trigger enum/convenience
method set rather than duplicating the recipient-config + throttle + delivery-channel
plumbing. This is a specific instance of the general "reuse over new infrastructure" bias,
but the signal to look for is narrower and more mechanical: "does an existing pipeline
already know WHO to notify and HOW OFTEN to avoid spamming them" — if yes, that's the
expensive part already solved.

For Playwright/browser verification of tabbed or conditionally-rendered UI: always identify
which UI state actually contains the changed element BEFORE writing the assertion, and script
the interaction (click) to reach it — a screenshot of the default/first-loaded state proves
nothing about a change that only renders under a different tab/filter/expanded-state.

## Connections to Existing Knowledge

- [[seo-god-generic-fix-verification-auto-reopen-861]] — the detection half this PR extends.
- [[seo-god-worktree-frontend-browser-verification-without-backend-804]] — the mocked-API
  Playwright recipe this session reused end-to-end; this doc adds the tabbed-UI interaction
  gotcha that recipe didn't cover.
- [[stalled-design-decision-gate-resolve-with-documented-default-749]] — same pattern applied
  here: rather than re-escalating "should this auto-reopen the ClickUp task", implemented the
  reversible, additive half (notification) and filed the riskier half (external API writes
  needing a new identity-link design) as an explicit follow-up task (943) instead of guessing.
