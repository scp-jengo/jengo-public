---
title: gh pr view --json statusCheckRollup can return [] even when a real, pending CI check exists
source: task 869em0kk1 (a client Insights, PR #1156), 2026-08-20
type: discovery
date_integrated: 2026-08-20
tags: [github-cli, ci-verification, review-status-misfire, gh-pr-checks]
relevance_to_jengo: directly affects the REVIEW-STATUS MISFIRE SHORT-CIRCUIT protocol's PR-health check, which is run on nearly every TODO/REVIEW dispatch that finds status=review with an open PR
---

# gh pr view --json statusCheckRollup misses pending commit-status-API checks

## Core Claims
1. `gh pr view --repo <owner/repo> --json statusCheckRollup` returned `[]` (empty array) for
   PR #1156 on a client-platform, even though the PR had a real, live, currently-pending CI
   check attached to its head commit.
2. `gh pr checks 1156 --repo <owner/repo>` on the exact same PR, at the exact same moment,
   correctly showed: `jengo/self-hosted-tests  pending  0    Running backend + frontend suites on dev server`.
3. The existing "no checks reported is a vacuous pass" knowledge
   (`headless-orchestration...` / task 869e36tvh, PR #425) is about a repo with genuinely NO CI
   pipeline configured at all. This is a different failure mode: CI IS configured and running,
   but one of `gh`'s two check-listing code paths doesn't see it.

## Key Concepts
- GitHub exposes CI/check state through two distinct, non-overlapping APIs: the newer
  **Checks API** (GitHub Actions-style "check runs") and the legacy **Commit Status API**
  (`POST /repos/.../statuses/:sha`, what self-hosted CI runners posting via a plain webhook/
  curl call typically use). `jengo/self-hosted-tests` here is a Commit Status, not a Check Run.
- `gh pr view --json statusCheckRollup` and `gh pr checks` are NOT guaranteed to draw from the
  same merged view of both APIs in every gh version/repo configuration — confirmed empirically
  they diverged on this exact PR at this exact moment. `gh pr checks` was the one that showed
  the real state.

## Key Relations
- A TODO/REVIEW-dispatched session relying solely on `--json statusCheckRollup` (as this
  session's own prompt instructs: "gh pr view <N> --repo <owner/repo> --json
  statusCheckRollup,reviewDecision,mergeable") can misread a repo with real, currently-running
  CI as "no CI configured" and treat an empty rollup as a free vacuous pass, when in fact a
  check is genuinely in flight (or, worse in a future case, could be genuinely FAILING without
  ever showing up in the rollup).
- `gh pr checks <N>` is the more complete signal for repos using Commit-Status-based CI
  (self-hosted runners posting plain status updates, common in this ecosystem's a client-platform
  `jengo/self-hosted-tests` runner). Run BOTH, not just `--json statusCheckRollup`, before
  concluding a PR has no CI or drawing a rollup-based verdict.

## Implications for Jengo
When executing the REVIEW-STATUS MISFIRE SHORT-CIRCUIT's condition-1 CI check, run
`gh pr checks <N> --repo <owner/repo>` in addition to (not instead of) `gh pr view --json
statusCheckRollup` — an empty rollup array is not sufficient evidence of "no CI configured";
confirm with `gh pr checks` before treating it as a vacuous pass, since a repo can have a real,
pending-or-failing Commit-Status check the rollup JSON simply doesn't surface.

## Connections to Existing Knowledge
- Directly extends/qualifies the vacuous-pass guidance from task 869e36tvh / PR #425
  (statusCheckRollup empty array == genuinely no CI). That guidance is still correct for repos
  with truly no CI; this note adds the sibling case where CI exists but one `gh` view of it is
  blind to it.
- Same task family as the broader REVIEW-STATUS MISFIRE SHORT-CIRCUIT protocol baked into
  `AgentCoordinator.cs`'s TODO/REVIEW prompt builders.

## Actionable Takeaways
- Always pair `gh pr view --json statusCheckRollup` with `gh pr checks <N>` when evaluating PR
  health under the REVIEW-STATUS MISFIRE SHORT-CIRCUIT or LOOP-BREAKER paths — treat them as
  two independent, non-redundant signals, not a primary+backup pair.
- If `gh pr checks` shows a PENDING self-hosted check with no fast resolution in sight, do not
  block on it indefinitely — poll briefly (a few tries, ~8s apart), and if still pending,
  independently verify (build/lint/test in a matching worktree) rather than waiting arbitrarily
  long for a slow self-hosted runner.
