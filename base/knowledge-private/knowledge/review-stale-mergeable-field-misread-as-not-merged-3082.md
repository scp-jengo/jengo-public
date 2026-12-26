---
name: review-stale-mergeable-field-misread-as-not-merged-3082
description: A PR already merged got wrongly reverted from testing back to review because a re-check read the post-merge mergeable/mergeStateStatus fields (UNKNOWN) instead of state/mergedAt
metadata:
  type: knowledge
---

# Stale mergeable/mergeStateStatus post-merge misread as "not merged"

Task 3082 (a client-ride, PR #17, TS18048 fix): a review session correctly merged the PR
(`gh pr merge`), confirmed it, and moved the task to `testing`. ~50 minutes later, a
second check on the same task posted "PR is NOT merged, self-hosted check reports
failure, merge state UNSTABLE" and reverted the task to `review`.

Live re-check (this session) proved the merge was real and never undone:
`gh pr view 17 --json state,mergedAt,mergeCommit` returned
`state=MERGED`, `mergedAt=2026-09-10T08:49:13Z`, and the merge commit
(`3ac3695`) is master's actual current HEAD. GitHub does not support un-merging a
merged PR, so the second session's "not merged" conclusion had to be a misread, not a
real state change.

Root cause (reconstructed): once a PR is merged, `mergeable` and `mergeStateStatus`
both permanently read `"UNKNOWN"` — they're merge-readiness computations that stop
applying the moment there's nothing left to merge. A check that branches on
`mergeable != "MERGEABLE"` (or `mergeStateStatus == "UNSTABLE"`) without first checking
`state`/`mergedAt` will treat an already-merged PR exactly like a still-open, blocked
one. The commit-status endpoint compounds this: `commits/<PR-head-sha>/status` still
correctly reports the real failing `jengo/self-hosted-tests` check (a known,
already-documented API-suite flake unrelated to this passenger-only change) — but that
failing status was measured against the pre-merge PR head, and it says nothing about
whether the merge itself happened afterward, since this repo (a client-ride) has no branch
protection gating the merge on that check (master-only trunk, no CI gate — see
[[a client-ride-master-trunk-no-ci-batch-tasks]]).

**Fix / rule**: whenever a status/merge check on a PR needs to answer "is this
actually merged", read `state`/`mergedAt` directly — never infer it from
`mergeable`/`mergeStateStatus`, which both go to `UNKNOWN` post-merge and can look
exactly like "still blocked, not mergeable" to a check that doesn't branch on `state`
first. This produced a full wasted review round-trip (todo→review→testing→review) with
zero real defect — independently re-verified from scratch (fresh worktree, pnpm
install/generate/typecheck/build/test) after this session's own re-check, matching
every claim the falsely-reverted session had already made.

See also [[orchestrator-review-status-reque-loop]] (a different verdict-never-actuated
shape) — this is the sibling failure mode where the verdict WAS actuated correctly the
first time, and a later re-check undid it based on a field-selection mistake.
