# Rollback target "previous sha of the latest job" degenerates once a forced Redeploy exists (task 6174, review round 2)

**Where:** jengo-agi, `wwwroot/index.html` Control Center tab (`ccRollback`), `AgentDeployReconciler.ExecuteDeployAsync`, PR <github-org>/jengo-agi#310 (merged b3e3c81, 2026-10-20).

## The pattern
A UI "undo / roll back" that reads `previousCommitSha` from the NEWEST job is only correct while every job changes what runs.
`ExecuteDeployAsync` stores `job.PreviousCommitSha = actualState.RunningCommitSha` at job start. A forced Redeploy of an in-sync
manifest (the `?force=true` option the implementer round added so Redeploy is not a no-op) therefore records the commit that is
ALREADY running as its "previous" one. Sequence: Deploy A -> B (job1: prev=A), Redeploy (job2: prev=B, running=B), Rollback ->
reads job2 -> pins `desiredVersion = B` -> forced redeploy of B -> toast "Rollback job started", nothing rolled back.

## How it was found
Not by the 3149-test run, not by the 17 Chromium checks (the mock only had ONE job per manifest). Found by reading how the
newly-forceable action feeds the next action: every PR that makes an idempotent re-run possible ("force", "retry now",
"redeploy anyway") should be traced into whatever reads "the last run" afterwards (rollback, undo, revert, "previous version").
Reproduced first (added a newer redeploy job to the browser mock: pinned `bbbbbbbb` = the running sha), then fixed, then re-ran
(pinned the older sha `aaaaaaaa`).

## Fix
`ccRollbackTarget(manifestId)`: newest job (ccJobs is newest-first) with a `previousCommitSha` that differs from the running sha
(`ccHealthMap[id].runningCommitSha`). No such job -> "No earlier commit SHA recorded" toast instead of a false success.

## Reuse
- When reviewing a PR that adds a "force/redo even if unchanged" path, grep for consumers of `previous*`/`last*`/`undo` data and
  check them against a history whose newest entry is a no-op re-run.
- Browser mocks for history-driven buttons need at least two entries, the newest one a no-op, not a single clean job.
- Related, same reconciler: DetectDrift compares the cached running vs cached desired sha and never `manifest.DesiredVersion`
  (see agent-deploy-drift-compares-cached-shas-not-manifest-desired-version-redeploy-rollback-need-force-6174.md), so "Reconcile
  All" still does not pick up an edited desiredVersion; only the per-manifest forced Redeploy does. Open follow-up, not in #310.
