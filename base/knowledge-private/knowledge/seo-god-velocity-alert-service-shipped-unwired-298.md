# SEO God: velocity alert service shipped in PR #482, never called from production (task 298)

## What happened

PR #482 (Step 16 of the pSEO Velocity Integration umbrella, 869d7x2fn) shipped a
complete Slack/email alerting stack for velocity-gate violations: `VelocityAlertService`,
Slack + email sinks, an in-memory 6h throttle, `VelocityAlertingOptions` config, DI
wiring in `Program.cs`, and a fully unit-tested `VelocityTriggerEvaluator` (the 4 pure
trigger rules: sprint-cap ≥80%, cooldown-abuse ≥3/24h, low-indexation <80% on a closed
batch, drift-block). Four separate re-verification rounds (all migrated ClickUp comments
on task 298) confirmed the PR, confirmed CI was red only from inherited Hazina/net10
base-branch debt, and recommended merging with no further action.

Nobody ever called it. A 2026-08-25/26 QA round (comment 2480) grepped the deployed
backend for `IVelocityAlertService.Raise*Async` call sites and found none outside the
test suite — `VelocityGuardService`, `SprintService`, and `PhaseService` all had the
trigger *conditions* they needed (sprint cap %, cooldown violations, indexation,
phase regressions) but never invoked the alert service. The task was returned to `todo`.

This is the same meta-pattern as [[seo-god-page-assembly-orchestrator-566-pr671-review]]
and the broader "opt-in wiring gap" family: a step ships a well-tested service/library
correctly, and a *separate* step is implicitly responsible for calling it from a real
code path — but nothing enforces that the second step actually happens. All the trigger
logic's own unit tests pass because they test the pure function in isolation, not
whether anything in production calls it.

## The fix pattern that worked

1. Grep every `Raise*Async`/`Trigger*`-shaped interface method the shipped service
   exposes for real call sites (`grep -rn "IVelocityAlertService" --include=*.cs`,
   excluding test dirs). Zero non-DI, non-test hits is the smoking gun.
2. For each of the 4 (or N) named triggers, find the *one* real, already-existing code
   path that already computes the exact state needed to decide the trigger — don't
   invent new detection logic, just call the alert from where the decision already
   happens. Prefer a call site tied to a real state change (a batch actually shipping)
   over an advisory/polled one (a preflight-check endpoint a UI panel might call
   repeatedly) — the latter risks false-firing count-based triggers like
   cooldown-abuse on ordinary UI usage.
3. **Grep earlier steps' docstrings for an explicit reservation.** `IPhaseAlertService`
   in `PhaseService.cs` (Step 14) carried the docstring "Step-14 ships a logger-only
   fallback; Step 16 (alerting infra) will register a Slack/email implementation that
   reuses the same interface." That is a designed extension point left specifically for
   this task — implementing `VelocityPhaseAlertService : IPhaseAlertService` and
   swapping the DI registration required zero changes to `PhaseService.cs` itself. This
   is a stronger signal than reverse-engineering an integration point from scratch, and
   worth searching for explicitly (`grep -rn "Step 16\|Step $N" --include=*.cs`) before
   picking your own place to wire in.
4. Where the true detection logic for a trigger doesn't have a live caller yet (here:
   `SEOGod.Services.SEO.TopicalFocusRule`, the real drift Block-decision point — the
   `VelocityGuardService` rule-chain slot for it is still a Step-6-pending stub that
   always passes), wire the alert call into the *decision point* anyway via an optional
   constructor dependency, defaulting to `null`/no-op for existing callers. The alert
   fires automatically once a future step's caller lands, and the wiring itself is
   still unit-testable today by driving the decision method directly.

## How to apply

When a task like this reads as "wire the alert/notification/telemetry service into X",
first `grep` for the service's own public methods across the whole backend, excluding
tests and its own DI registration line, before writing any new detection logic — the
gap is almost always "service built, nothing calls it," not "service is broken."

## Related

- [[seo-god-page-assembly-orchestrator-566-pr671-review]] — same opt-in-wiring-gap
  family, audit every call site of the newly-orchestrated method
- `stale-comment-claiming-shared-content-locates-missing-wiring.md` — same root
  technique (grep the claimed function's call sites) applied to a different symptom
- [[review-stub-provider-hard-dependency-not-swapped-after-predecessor-merges-555]] —
  same family, one step removed: there a hard-dependency stub is never swapped once its
  predecessor merges; here a Step-4 always-Pass rule-chain stub is never swapped for the
  real rule a later step ships under a different, same-named class.

## Update — 2026-08-26, the predicted TopicalFocusRule gap confirmed and fixed

Point 4 above named the exact next occurrence before it was even reported: "the
`VelocityGuardService` rule-chain slot for it is still a Step-6-pending stub that always
passes." QA independently confirmed this live 2026-08-26 (task 308, comment 2470) and it
was fixed in PR #714 — same pattern as `VelocityPhaseAlertService`/`IPhaseAlertService`:
`VelocityGuardService` now precomputes the real `SEOGod.Services.SEO.TopicalFocusRule`'s
async verdict per-preflight and hands it to the synchronous `Velocity.Rules.TopicalFocusRule`
via a new `VelocityContext.TopicalFocusResult` property, so `IVelocityRule.Evaluate` stays
sync for every rule.

**This is a recurring shape specific to this codebase's pSEO Velocity series, not a
one-off**: `SEOGod.Services.Velocity.Rules.<X>Rule` (the Step-4 stub registered as
`IVelocityRule` in `Program.cs`) and `SEOGod.Services.SEO.<X>Rule` (the real, later-step
implementation, registered separately in `Program.cs` but never consumed by
`VelocityGuardService`) share the exact same class name across two namespaces. A build
succeeds and every test passes either way, because DI only ever resolves the stub — there
is no compile-time signal that the swap never happened.

**Confirmed still-open instance, same shape, at time of writing**: Step 7's
`InformationGainRule` — `SEOGod.Services.SEO.InformationGainRule` (async scorer, DI-registered
`Program.cs:447`, never called) vs. `SEOGod.Services.Velocity.Rules.InformationGainRule` (the
still-wired always-Pass stub, `Program.cs:607`). Task 307 (Step 7) already scopes the wiring
in its own acceptance criteria ("InformationGainRule blocks below floor"), so no separate
follow-up ticket was filed — a heads-up comment pointing at PR #714's exact fix shape was left
on task 307 instead. When task 307 is picked up, apply the identical pattern: load the
candidate post once in `VelocityGuardService.EvaluateAsync`, call the real rule's async method,
carry the result via a new `VelocityContext` property, keep `Velocity.Rules.InformationGainRule`
synchronous.

## Update — 2026-08-26, InformationGainRule fixed too (PR #722); one prediction correction

Task 307 was picked up the same day and fixed in PR #722, closing the last open instance of
this shape in the Velocity rule chain (both `TopicalFocusRule` and `InformationGainRule` are
now real). One detail in the prediction above was wrong and worth flagging for the *next*
occurrence: it assumed the real Step-N rule would always be **async** like
`SEOGod.Services.SEO.TopicalFocusRule` (which needs an embedding/centroid DB lookup). That's
not universal — `SEOGod.Services.SEO.InformationGainRule.Evaluate(html, priorFingerprints)` is
a **pure synchronous** scorer (regex over HTML, no I/O of its own). `VelocityGuardService` still
had to do its own I/O first (load the candidate post's `Content`, plus the last N *published*
posts' HTML to build `priorFingerprints` via `StructuralFingerprint.FromHtml`), but the rule
call itself is a plain synchronous method call, not an `await`.

**Generalize the pattern correctly**: the fix shape is "`VelocityGuardService` does whatever I/O
the real `SEOGod.Services.SEO.<X>Rule` needs (sync or async), calls it once per preflight, and
stashes the result on a new `VelocityContext.<X>Result` property so `Velocity.Rules.<X>Rule`
stays a synchronous `IVelocityRule`" — not "call the real rule's *async* method" specifically.
Check the real rule's own method signature before assuming await is needed.

One more thing worth a permanent test-fixture note for whoever touches `VelocityGuardServiceTests`
next: seeding a `BlogPost` with trivial placeholder content (the old default was literally
`"Body"`) silently made every *other* rule's test (`SprintCap`, `Cooldown`, `BatchSize`) start
failing the moment `InformationGainRule` went live, because `"Body"` scores ~0 against a floor of
60. The fix was a shared rich-content default (code block + table + alt-text image + numeric data
+ blockquote + `[data-component]` widget, ~70 pts) that clears the floor on its own, with tests
that exercise `InformationGainRule` itself passing their own low/template-matching content
explicitly. Any future Velocity rule that scores real post *content* (not just metadata like
GSC/sprint state) needs the same treatment in this fixture, or it will look like unrelated tests
broke.
