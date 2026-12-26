---
id: develop-merge-target-moves-during-high-sibling-pr-churn-557
tags: [git, merge-conflict, seo-god, ef-core, ci]
domain: git
---
# On a high-PR-velocity repo, `develop` can move again before your own merge-conflict fix even gets its mergeable check — treat reconciliation as loop-until-stable, not one-shot

## Context

Task 557 (SEO God, "brand entity consistency audit"): a prior session had opened PR #678,
fully implemented the feature, marked it ready, but never posted to ClickUp or moved the task
off `todo` (matches `watchdog-live-implementation-never-posted-to-clickup-869em1mcp.md`). Picked
it up, independently re-verified the existing implementation, then had to reconcile the branch
against `develop`.

## What happened

`gh pr view 678 --json mergeable` showed `CONFLICTING`. Diagnosed 6 conflicting files
(`AGENT_PROGRESS.md`, `TokenCostsConfig.cs`/`appsettings.TokenCosts.json`,
`SEOGodDbContext.cs`, the EF model snapshot, `useTokenCosts.ts`) — all additive registrations
from 5 sibling PRs (556/558/562/567/571) that had landed in parallel. Resolved all of them
(combine-both-sides, alphabetical-order reconstruction for the EF snapshot per the existing
[[seo-god-gbp-service-gap-analysis-571-pr664-review2]] pattern), rebuilt clean, ran the full
test suite (413 + 758 passing), committed, pushed.

Immediately polled `gh pr view --json mergeable` per the standard "poll 3-4x until it resolves"
guidance in the TODO-task prompt. It came back `CONFLICTING` again — on the FIRST poll, not a
transient `UNKNOWN`. `git fetch origin develop` showed a 6th sibling PR (562, "AI brand
visibility monitoring") had merged into `develop` in the few minutes it took to resolve the
first 6 conflicts, build, test, and push. The prompt's "poll mergeable 3-4x, ~4s apart" guidance
assumes `develop` is static during that window — on a repo where a sibling PR can land every
few minutes (this repo had 15+ open feature-branch worktrees simultaneously at the time), it
is not.

## Fix — loop, don't poll-once

Treat post-conflict-resolution reconciliation as **loop until `mergeable` is stable across two
consecutive live checks**, not a single merge → push → poll:

1. Resolve conflicts, rebuild, retest, commit, push.
2. Poll `mergeable`. If `CONFLICTING` again: `git fetch origin <base>`, diff `HEAD..origin/<base>`
   for new commits, and repeat step 1 for whatever NEW conflicts those introduce (usually the
   same class — another sibling PR's own additive registration in the same shared files) rather
   than assuming your first fix was wrong.
3. Only trust `MERGEABLE` once it holds on a poll taken AFTER a `git fetch` confirms `develop`
   has not moved since your last push.

In this instance the second round was smaller (one file, `AGENT_PROGRESS.md`, since the other
5 shared files' registrations all auto-merged cleanly against the 6th sibling's changes) —
each round tends to shrink as fewer distinct shared files remain contested, but do not assume
zero further rounds until confirmed live.

## Compounding factor: repo-wide CI billing block

CI on this repo has been down for months on a GitHub Actions billing failure (see
[[github-actions-billing-failure-signature]], task 575 tracks it — this is now a 7th confirmed
occurrence, same symptom). This means the `mergeable` GraphQL field (computed by GitHub
independent of Actions) is the ONLY live automated signal available for this class of
reconciliation work — local `dotnet build`/`dotnet test`/`vitest run` has to substitute for the
CI check that would normally confirm the merge didn't break anything.

## Takeaway

On a repo running many concurrent sibling feature branches, do not treat "conflicts resolved,
pushed, mergeable checked once" as done. Build the expectation that `develop` is a moving
target for as long as your own reconciliation takes, and budget for at least one more
fetch-diff-resolve round after the first push.

## Second confirmed occurrence (2026-08-21/22, same repo, task 554/PR #683)

Independent review session, same pattern, same session window as the original (both were
racing the same wave of sibling PR merges — 556, 567, 562 landing back-to-back). First
`gh pr view --json mergeable` read `CONFLICTING` before any push (2 sibling PRs — 556 and 567
— had already merged since the PR was opened). Resolved 2 files (`SEOGodDbContext.cs`, the EF
snapshot — both purely additive DbSet/entity-config interleaving), rebuilt, retested, pushed.
Polled `mergeable` again ~15-20s later: still `CONFLICTING`, `behind_by` had gone from 0 to 1 —
a THIRD sibling (562, "AI brand visibility monitoring") had merged during the build+test
window alone (not even during conflict resolution itself). Second round added a new recurring
conflict file not on the original doc's list: `backend/SEOGod.API/Program.cs` (both sides
registering their own `RecurringJob.AddOrUpdate<...>()` call in the same startup block) —
confirms the "additive registration" conflict class extends beyond DbContext/EF-snapshot/
AGENT_PROGRESS.md to any shared startup-wiring file (DI registrations, Hangfire job
registrations, route tables) when sibling PRs each append their own entry. Third `mergeable`
poll (after a `git fetch` confirmed no further develop movement) came back clean —
`MERGEABLE`. Confirms the loop-until-stable strategy (not poll-once) as the correct approach;
budgeted for exactly the "at least one more round" the original doc predicted.
