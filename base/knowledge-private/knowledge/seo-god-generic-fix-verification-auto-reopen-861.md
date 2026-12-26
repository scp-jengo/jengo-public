---
title: Generic Fix-Verification / Auto-Reopen on Regression (SEO God AuditIssue)
source: JengoWork task 861, board 5, PR #749
type: pattern
date_integrated: 2026-08-28
tags: [seo-god, regression-detection, ef-core, audit-checkers, composite-key, cost-scoping]
relevance_to_jengo: reusable design for "did a claimed fix actually stick" across any
  agent-run checker/auditor system, not just SEO God — the same meta-pattern showed up
  identically in Jengo's own dev-task lifecycle (tasks marked done/closed against fixes
  that regressed weeks later)
---

# Generic Fix-Verification / Auto-Reopen on Regression

## Core Claims

1. A finding that gets marked "fixed" and later silently regresses is invisible to a
   system whose only historical signal is "does this condition currently hold" — nothing
   distinguishes "never touched" from "was fixed, then broke again" unless the system
   explicitly tracks the transition.
2. When N independent checkers already emit deterministic, per-condition identifying text
   (a title string that varies by bot name / schema type / page — not free text), that
   text can serve as the cross-run identity key directly. A dedicated "check key" field
   requiring updates to every checker call site is not needed to get real regression
   tracking — it only becomes necessary if the existing text is NOT actually deterministic
   per condition (verify this per-checker before assuming, don't guess).
3. "Re-run the check on close / on a schedule" does not require inventing a NEW schedule
   or a NEW targeted re-probe when the system already has a periodic full-scan trigger
   (a "Run Audit" button, or any future recurring job) — piggybacking regression detection
   onto every existing scan completion gets the same effect with zero new load, and is the
   more conservative default when a prior sibling feature's own doc comment already argued
   against adding scan frequency for cost reasons.

## Key Concepts

- **Check identity across runs**: the tuple that must stay stable for "is this the SAME
  finding as last time" to be answerable. Here: `(Category, Title, PageUrl)` on SEO God's
  `AuditIssue` — all three already persisted, none added for this feature.
- **Three-state issue history, not two**: an issue is either (a) never seen before — new,
  (b) present in every run since it was first seen — open/unresolved, or (c) absent from
  the immediately-preceding run but present in an earlier one — a real regression. Only
  (c) is actionable as "a fix that didn't hold"; (b) is a different, older problem (nobody
  has fixed it yet) that alerting on every run would just be noise for.
- **Piggyback trigger vs. dedicated recurring job**: [[seo-god-ai-crawler-access-monitor]]
  (#794/#848) built a bespoke daily Hangfire job + its own history table specifically
  because a full audit crawl was too expensive to run daily just to check one thing. That
  reasoning does NOT generalize to "give every checker a monitor job" — the cheaper, more
  conservative move for a cross-cutting feature is to hook into the trigger that already
  exists (audit completion) rather than multiply recurring-job cost across every checker
  category.

## Architecture / Mechanism

`FixVerificationService.DetectRegressionsAsync(completedRun)`, called from
`TechnicalAuditService.RunAsync` right after a run's `AuditIssue` rows are persisted with
real Ids:

1. Find the immediately-preceding **completed** `AuditRun` for the same website. None →
   first-ever audit, nothing to compare, no-op.
2. Build the set of `(Category, Title, PageUrl)` present in that preceding run.
3. For each issue in the CURRENT run not in that set (i.e. it wasn't there last time):
   query whether the same triple existed in ANY run before the preceding one. If yes →
   regression: set `IsRegression=true` + `PreviouslyResolvedAt` = preceding run's
   `CompletedAt`, raise a `SEOAlert` with a before/after diff in `Details`. If no →
   genuinely new finding, not a regression.
4. Issues present in both current and preceding run are left alone — still-open, not
   newly-regressed, no alert (avoids alerting every single audit for something nobody has
   fixed yet).

This is O(issues-in-current-run) extra small DB queries per audit run — acceptable since
audits already do a full page crawl sequentially; not worth batching for the current scale.

## Implications for Jengo

- Before adding a new field/column/registry entry to make N existing things
  cross-referenceable, check whether an existing field is ALREADY deterministic enough to
  serve as the join key. Read 2-3 concrete call sites of the thing you're about to key on
  (here: `AuditIssueDraft` construction in 3 different checkers) before deciding a new key
  is required — the investigation cost of checking is much lower than the mechanical cost
  of touching 56 call sites across 11 files.
- When a task explicitly says "distinct from X and Y" (here: distinct from #794 the
  detection feature, and #848 the diagnosis feature), that is telling you the SCOPE
  boundary, not just prior art to skim — #794/#848 are the thing NOT to rebuild, and their
  existing bespoke pattern (own history table, own recurring job) is the anti-pattern this
  task is explicitly asking to stop repeating per-checker.
- A stale local base-repo checkout (used only for read/investigation, not the actual
  worktree) can silently hide recently-merged features referenced by name in a task
  description — `git fetch && git log --oneline -1 origin/<base>` vs `HEAD` before trusting
  "this file doesn't exist" as evidence a feature was never built. Confirmed here: the base
  repo was 20 commits behind and appeared to be missing `AiCrawlerAccessMonitorService.cs`,
  `AuditCategory.MetaTags`, and the per-bot WAF probe rewrite entirely — all of which exist
  on `origin/develop`, just not on the stale local branch.

## Connections to Existing Knowledge

- [[seo-god-github-cli-tokens-revoked-pr-creation-blocked]] — same vault-credential
  workaround used to open this task's PR (`owner/seo-god`, `unset GH_TOKEN` +
  `gh auth switch` insufficient, keyring token genuinely dead, vault credential live).
- [[seo-god-dashboard-health-toast-e2e-spec-stale-mock-806]] and the WAF-block /
  FAQPage-schema dogfooding cluster this task cites as its own motivating evidence
  (#725/#730 → #792/#793 → #846, and #775 → #847) — the exact recurring-regression pattern
  this feature is meant to close the loop on.

## Actionable Takeaways

- When asked to generalize a bespoke pattern (X built once for case A) to N other cases,
  default to the LEAST new infrastructure that achieves the generalization — reuse existing
  fields/triggers before adding new ones, and explicitly note in the PR why a more
  expensive sibling approach (a new per-check monitor table, a new recurring job) was
  deliberately not repeated.
- "Store the exact detection check that flagged it" from a feature request does not
  necessarily mean "add a new field literally named that" — it can be satisfied by an
  existing composite identity if it's already provably deterministic. Verify determinism
  by reading actual checker source before deciding the literal ask requires a schema
  change.
