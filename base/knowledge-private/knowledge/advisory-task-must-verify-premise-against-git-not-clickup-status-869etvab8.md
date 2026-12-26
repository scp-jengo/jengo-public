---
title: Advisory/recommendation tasks must verify their own stated premise against git history, not trust cited ClickUp task status
source: a client Insights, task 869etvab8 (WooCommerce vs Stripe payment decision)
type: discovery
date_integrated: 2026-09-01
tags: [a client-platform, clickup, advisory-task, stale-status, payments]
relevance_to_jengo: applies to any task whose deliverable is written analysis/recommendation rather than code — the premise in the task description is not verified fact
---

# Advisory tasks must verify their own premise, not just their own scope

## Core Claim

A ClickUp task that asks Jengo to produce a written recommendation (not code) can cite other
ClickUp tasks as evidence for its premise ("Partial Stripe wiring exists — see 869ecrqby,
869ebn59q, both parked in someday"), and that premise can be flatly wrong: both cited tasks were
actually **fully implemented, tested, and merged** (PR #739, PR #753) weeks before this task was
created — their ClickUp status just never got updated off `someday`/whatever it was pinned to
when they were queued. Writing the recommendation from the task description's characterization
alone, without checking git log against the files/systems it references, would have produced a
comparison built on a false starting point ("Stripe is partial") instead of the true one ("Stripe
is ~95% done, config-only remaining").

This is a different failure mode from the well-known "trust git/PR state over a comment's status
claim" rule that already exists for TODO/code tasks — that rule protects against re-implementing
already-shipped code. This one protects against **writing wrong analysis**: a recommendation
task has no code-diff safety net (no build/test failure will ever catch a wrong conclusion), so
the verification has to happen before the prose is written, not after.

## Mechanism

1. Task description names prior/adjacent ClickUp tasks as context ("see X, Y — both parked in
   someday").
2. Trusting that characterization at face value would flip the entire recommendation: "finish
   Stripe" sounds like unfinished, risky, effort-unknown work when in fact — per `git log
   --oneline -- <the relevant service/controller paths>` and reading the resulting PRs' own
   after-the-fact admin guides (`docs/*-GUIDE.md`, which existed and were dated/task-tagged) — it
   was a config-and-pricing-decision task, not an engineering one.
3. The correct check is cheap: `git log --oneline -15 -- <dir the task's own "what exists"
   claim points at>` surfaces the merged PRs in seconds; reading one or two of the resulting
   files (entities, controllers, an admin guide doc if one exists) confirms depth of completion
   far faster than re-deriving it from ClickUp comments (which, per the stale-someday status,
   would have said nothing).

## Implications for Jengo

- Before writing any comparison/analysis/recommendation-as-a-comment task, run the same
  git-history sanity check used for code tasks (`git log -- <path>`) against every "what
  currently exists" claim in the task description — including claims about OTHER cited tasks'
  completion state. A cited task's ClickUp status is not proof of what shipped; git history is.
- This matters most for exactly this task shape: "decide between building X ourselves vs. buying
  a third-party tool," because the effort estimate for "finish X ourselves" is the single number
  most likely to be wrong if the premise is stale — and it's the number that decides the
  recommendation.
- Concretely on a client-platform: `docs/REPORT-PAYMENTS-GUIDE.md` and `docs/SUBSCRIPTIONS-GUIDE.md`
  are living, dated, task-ID-tagged admin runbooks for a third party/a third party — check for a matching
  `docs/*-GUIDE.md` before assuming a claimed-partial backend feature has no such documentation;
  its existence alone is strong evidence the feature is admin-usable today, not merely coded.

## Connections to Existing Knowledge

- Same task family as `a client-orphaned-parallel-payment-system-plus-cross-system-identity-bridge.md`
  (869ebn59q PR #769) — that doc covers the code-level architecture of the payment/entitlement
  bridge this task's recommendation relies on; this doc covers the meta-level lesson about
  trusting the task description that led to finding it.
- Generalizes the existing "PR-ALREADY-MERGED SHORT-CIRCUIT" / "terminal-status misfire" family
  of checks (built for TODO/review dispatch) to a new task shape (advisory/recommendation) where
  no such check previously existed in the dispatch prompt.

## Actionable Takeaways

- For any future "produce a written recommendation" ClickUp task on any project: treat every
  factual claim in the description (including "task X is still partial/parked") as unverified
  until checked against git log / merged PRs, exactly like the TODO-flow's own PR-already-merged
  short-circuit — just applied to the premise instead of to duplicate-implementation risk.
