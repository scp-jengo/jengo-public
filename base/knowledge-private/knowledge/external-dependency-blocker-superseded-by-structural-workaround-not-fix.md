---
title: A task's own "external blocker, human must fix it" framing can be superseded by a structural workaround, not a repair
source: task 869eh5ycc (a client Insights, 2026-08-13)
type: pattern
date_integrated: 2026-08-13
tags: [clickup-routing, external-dependency-blocker, github-actions, ci-cd, self-hosted]
relevance_to_jengo: refines the existing "PR-ALREADY-MERGED SHORT-CIRCUIT" / external-dependency-blocker routing family in BuildTodoTaskPrompt
---

# External blocker framing superseded by structural workaround

## Core Claim

A task description can correctly diagnose the *symptom* ("GitHub Actions billing failed, every PR shows a red never-started check") and correctly identify that *fixing the named cause* requires a human ("only a human with billing access can pay the bill") — while still being wrong about what actually needs to happen, because the real resolution was to stop depending on the billable resource entirely, not to restore it. Repairing X and no-longer-needing-X are both valid resolutions to "X is broken"; a task's own prose only argued for the first.

## What Happened

Task 869eh5ycc described the a client-Insights GitHub Actions billing block and stated plainly: "Action needed: a human ... needs to update payment details ... This is not something an agent can fix (no billing credentials in vault for this)." That diagnosis was accurate as far as it went.

But the task's own comment thread (one comment, from the owner, posted the same day the task was created) already gave different direction: *"we wont use github actions that are billable, so turn off all these checks in the ci cd workflows. but make sure the system runs checks and unit tests itself before deployment."* — i.e. don't fix the billing, remove the dependency on it.

By the time this task was dispatched (2026-08-13), that direction had already been fully executed by a separate PR (#946, merged 2026-08-12, likely originating from sibling task 869eh547j mentioned in this task's own description) — `.github/workflows/*` deleted, replaced with `scripts/pr-test-agent.py`, a self-hosted runner scheduled every 10 min that runs the full backend+frontend test suites against the newest untested open-PR head and posts a real `jengo/self-hosted-tests` commit status via the GitHub API. Live verification confirmed it running and posting real green statuses, and confirmed `build-agent.py` (the actual deploy gate) independently runs both test suites and gates deploy on `tests_ok`.

## Why It Matters to Jengo

The existing prompt-embedded routing families (PR-ALREADY-MERGED SHORT-CIRCUIT, review-merged-code-external-dependency-blocker-routes-to-blocked) assume the *remaining* work, if any, is either "wait for the blocker to clear" or "a small agent-doable gap in the same shipped feature." This case is a third shape: the blocker itself was made irrelevant by a design change, and the task's own "human-only" self-diagnosis was the thing to distrust — not because it was factually wrong about billing, but because it implicitly assumed repair was the only path to resolution.

## Actionable Takeaways

- When a task frames itself as human-only-actionable due to an external paid-service failure (billing, quota, suspended account), don't stop at "can I fix the account" — check whether the dependency itself was since removed or replaced. Search recent commits/PRs (`git log --oneline -- .github/workflows`, or the relevant config path) for a structural workaround, not just a literal fix.
- Read every comment on the task, even a single one — a one-line human reply can override the entire premise the task description was written under.
- When verifying an infra/ops fix like this, don't stop at "the file was deleted" — confirm the replacement mechanism is actually alive and producing real output (scheduled task state = Ready is necessary but not sufficient; check `LastTaskResult`, tail the runner's own log, and confirm a real GitHub commit-status API call landed on a live PR).

## Connections to Existing Knowledge

- `review-merged-code-external-dependency-blocker-routes-to-blocked.md` — the more common case where the blocker genuinely still needs to clear before code work is meaningful; this doc is the counter-case where the blocker was designed away instead.
- `a client-insights-prod-migration-dry-run-first-policy.md` — same repo, same theme of build-agent.py as the trusted deploy gate.
