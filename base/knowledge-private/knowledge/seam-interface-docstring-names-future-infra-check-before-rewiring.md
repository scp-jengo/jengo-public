---
title: A seam interface's own docstring naming a future step is a live check, not just documentation — grep before re-designing
source: SEO God task 300 (Step 14, PhaseAdvancementButton follow-up), PR #723, 2026-08-26
type: pattern
date_integrated: 2026-08-26
tags: [seo-god, backend, dotnet, recurring-gap, opt-in-wiring-gap, investigative-technique, dependency-injection]
relevance_to_jengo: a cheap, high-confidence way to close a "feature works but degrades to a fallback" gap without touching the interface, its implementations' callers, or their tests — check whether the future infra the fallback's own docstring names has already shipped.
---

# A seam interface's own docstring naming a future step is a live check, not just documentation

## Core Claim

When Step 14 of SEO God's pSEO Velocity Integration shipped `PhaseService.RegressAsync`, it
deliberately designed `IPhaseAlertService` as a seam: the interface's own XML doc comment said
"Step 14 ships a logger-only fallback; Step 16 (alerting infra) will register a Slack/email
implementation that reuses the same interface." `LoggerPhaseAlertService`'s docstring repeated
the same promise. Four months later, live QA on task 300 found phase regressions still only
wrote a log line — nobody had gone back to fulfill that promise.

The fix was not to design a new integration point. `grep`-ing the repo for Step 16's own naming
convention (`VelocityAlertingOptions`, `IVelocityAlertSink`, `SlackVelocityAlertSink`,
`EmailVelocityAlertSink`) showed Step 16 had already shipped independently — fully implemented,
tested, and registered in `Program.cs` DI, just never connected to `IPhaseAlertService`. The
actual fix was a ~40-line adapter (`VelocityPhaseAlertService : IPhaseAlertService`) that looks
up the website name and forwards to the already-existing `IVelocityAlertService`. Zero changes
to `PhaseService`, `IPhaseAlertService`, or the pre-existing `PhaseServiceTests` — the seam
absorbed the new infra exactly as designed, because the interface was factored correctly the
first time. Only the DI registration and one new convenience method + trigger enum value were
needed.

## Key Relations

- A docstring on a *fallback implementation* class (not just the interface) that names a specific
  future step number/name is a structured promise, not decoration — treat it as a search query.
- "The feature degrades to a fallback" and "the feature is fully unimplemented" are different
  bugs with very different fix costs. Confirm which one you're looking at before proposing a
  redesign.
- This is a variant of [[stale-comment-claiming-shared-content-locates-missing-wiring]]: both
  patterns treat a comment/docstring as a literal, checkable claim about the codebase rather than
  prose to skim past. That pattern catches a false "already handled elsewhere" claim; this one
  catches a true-but-unfulfilled "will be handled later" promise.
- Connects to [[opt-in-wiring-gap-cluster]] — a sibling but distinct failure mode. That cluster is
  about a finished feature never being *mounted*/*called*; this is about a finished feature's
  *extension point* never being *filled in* once its promised infra actually landed.

## Implications for Jengo

Before proposing a new integration design for a "this only does the minimum right now" gap,
`grep` the fallback implementation's own docstring/comments for a named future step, then search
the repo for that step's own naming convention. If it already shipped, the fix is almost always a
small adapter plus a DI registration swap — cheaper, lower-risk, and requires no changes to the
already-tested consumer or its test suite. This generalizes beyond SEO God: any codebase using
the "ship a logger/no-op fallback behind a real interface, comment says a later step replaces it"
pattern is a candidate for this exact check.

## Connections to Existing Knowledge

- `stale-comment-claiming-shared-content-locates-missing-wiring.md`
- `a client-change-create-new-entitytype-opt-in-wiring-gap.md` / `a client-change-revert-new-entitytype-opt-in-wiring-gap.md`
- `seo-god-page-assembly-orchestrator-566-pr671-review.md` (sibling opt-in-wiring-gap instance, same project)

## Actionable Takeaways

- On any "works but only reaches the fallback" bug report, grep the fallback class's own
  docstring for a named future step before touching the interface or its existing consumers.
- When wiring the adapter, mirror the DI registration order to the real dependency graph (adapter
  registered near/after the infra it wraps) even though ASP.NET Core's container resolves lazily
  regardless of declaration order — it's a real readability signal for the next person reading
  `Program.cs` top to bottom.
