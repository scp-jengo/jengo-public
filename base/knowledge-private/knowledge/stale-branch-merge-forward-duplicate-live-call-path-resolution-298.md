---
title: Stale-branch merge-forward add/add conflict — resolve by which side has a real live call path
source: SEO God task 298 (Step 16/18 pSEO Velocity — telemetry + alerting on gate violations), PR #771
type: pattern
date_integrated: 2026-08-30
tags: [git-merge, conflict-resolution, stale-worktree, duplicate-implementation, pseo-velocity]
relevance_to_jengo: recurring failure mode for any long-lived worktree resumed after a multi-day
  gap (blocked-then-resumed branches, gh-auth outages, needs-input round trips) — a stale branch
  and develop can independently solve the same sub-problem under the same class/file name, and a
  naive merge either silently ships a redundant duplicate or produces an unresolvable add/add
  conflict.
---

# Stale-branch merge-forward: resolve add/add duplicates by which side has a real live call path

## Core Claims

1. A worktree/branch pushed but never merged (blocked by an external outage — e.g. gh CLI auth,
   `needs input`, a long review round trip) can sit stale for days while `develop` keeps moving.
   Sibling tasks on the SAME umbrella/epic frequently close part of the exact gap the stale
   branch was built to close, independently, under the same class name and file path.
2. When this happens, `git merge origin/develop` surfaces it as an add/add or content conflict —
   but the conflict markers alone do not tell you which side is correct. Naively keeping "your"
   side re-introduces a redundant/dead implementation; naively taking develop's side risks
   discarding real work if develop's version is actually the shallower one.
3. **The tiebreaker: which side's code is reachable from a genuinely live production call path
   right now?** Trace the actual call graph on `origin/develop` (not intent, not comments, not an
   old AGENT_PROGRESS.md note) to the entry point a real user/request path hits. The version wired
   into a live call site wins; the version that would need a caller that doesn't exist yet loses,
   even if it was "more correct" in isolation.

## Key Concepts

- **Add/add conflict**: both branches independently created a file at the same path. Git cannot
  auto-merge two unrelated implementations of the same class — it just flags both bodies as
  conflicting hunks.
- **Live call path**: a chain of real (non-test) method calls from an HTTP entry point, background
  worker, or other genuinely-invoked-in-production root, down to the code under question. A class
  can be fully implemented, unit-tested, and DI-registered and STILL have no live call path if
  nothing in production ever constructs the request that would reach it.
- **Superseding sibling work**: on a multi-step umbrella/epic (e.g. "Step 16 of 18"), a LATER
  sibling step's own follow-up PR can independently close part of an EARLIER step's remaining gap,
  because both steps converge on the same underlying integration point (here: the Step-16 alert
  service becoming the generic Slack/email sink every later step wires into).

## Architecture / Mechanism

Concretely, on task 298 (this session):
- The stale branch (`fix/298-velocity-alert-wiring`, cut 2026-08-26) added its OWN
  `VelocityPhaseAlertService.cs` wiring drift/indexation-reasoned phase regressions to Slack/email,
  and its OWN drift-alert call inside `VelocityGuardService.EvaluateAsync`.
- In the 4 days it sat blocked (gh CLI auth was repo-wide broken), sibling task 300's own follow-up
  PR (#723) shipped a DIFFERENT `VelocityPhaseAlertService.cs` at the identical path — wiring ALL
  phase regressions (a superset) — and got merged to `develop`. Separately, `develop`'s own Step
  6/10 completion work restructured `VelocityGuardService` to call
  `SEOGod.Services.SEO.TopicalFocusRule.EvaluateAsync` live from `BuildContextAsync` — which this
  session's own earlier (2026-08-26) commit had ALREADY patched to raise the same drift-blocked
  alert, but at the time believed dead code ("no live caller exists yet").
- Merging surfaced this as one add/add conflict (`VelocityPhaseAlertService.cs`) and one content
  conflict spanning the constructor/tail of `VelocityGuardService.cs`. Tracing `BuildContextAsync`
  on `origin/develop` showed `TopicalFocusRule.EvaluateAsync` genuinely is called from both live
  entry points (`EvaluateAsync`/`EvaluatePreviewAsync`) — so that alert call, believed dead 4 days
  earlier, was now live. Resolution: keep develop's `VelocityPhaseAlertService.cs` wholesale (drop
  the branch's own rewrite + its now-redundant test file), and keep develop's
  `VelocityGuardService.cs` wholesale too (drop the branch's now-redundant second alert call and
  its `_alerts` field/constructor param) — because BOTH of the branch's original additions in this
  area were now dead weight duplicating a live path that already existed on develop.
  The branch's OTHER wiring (`SprintService` cooldown-abuse/sprint-cap, `GscIngestionWorker`
  low-indexation) had no sibling collision and merged/combined cleanly — only the phase-alert
  and drift-alert wiring specifically needed this live-call-path tiebreaker.

## Implications for Jengo

- Before resolving ANY add/add or structural conflict during a merge-forward, do not default to
  "keep my side" (loss-averse) or "take develop's side" (path-of-least-resistance). Grep the
  ACTUAL call graph on `origin/develop` for both candidate implementations before choosing.
- A prior session's own AGENT_PROGRESS.md note ("no live caller exists yet — out of scope") can go
  stale between when it was written and when the branch is finally merged forward, if unrelated
  develop work independently wires up the caller in the meantime. Don't trust an old note's
  "dead code" claim without re-verifying live on the CURRENT develop tip.
- When dropping a branch's own redundant work in favor of develop's version, also drop the
  matching redundant TEST file (same-name test files can exist at different paths on each side —
  e.g. `Tests/Velocity/XTests.cs` vs `Tests/XTests.cs` — so git may not flag them as conflicting at
  all, even though one now asserts against dead code).

## Connections to Existing Knowledge

- [[abandoned-worktree-reuse-reintroduces-cut-scope]] — same family of bug (a stale branch's
  content can be wrong for the CURRENT state of the task/repo), different cause (scope narrowing
  vs. sibling-task convergence).
- [[worktree-pending-diff-prior-session]] — covers detecting and adopting a stale worktree's
  uncommitted diff; this doc picks up one step later, once that diff is being merged forward and
  collides with independent upstream progress.
- [[verify-migration-chain-fix-against-unmerged-predecessor-throwaway-worktree]] — same underlying
  principle (verify against the real current state of a dependency, not an assumption) applied to
  EF migrations instead of a merge conflict.

## Actionable Takeaways

- On any task resuming a branch pushed >1-2 days ago (gh auth outage, needs-input round trip, long
  review cycle): budget explicit time for `git log --oneline --all -i --grep "<topic>"` and a
  call-graph trace on `origin/develop` for the SPECIFIC sub-feature your branch touches, before
  assuming your branch's version is still the authoritative one.
- When an add/add conflict names a file whose class also has a docstring/comment claiming "not yet
  called by any live path" (from EITHER side), re-verify that claim against the CURRENT develop
  tip — it is exactly the kind of claim that silently goes stale.
