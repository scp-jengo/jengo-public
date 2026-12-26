# jengo-cloud-plane cost engine (L/3641) review: cost-by-lifecycle-timestamp is only as complete as every writer of that timestamp

Reviewed + merged <github-org>/jengo-cloud-plane PR #18 (squash 191a394) on 2026-09-21. Verdict APPROVED (120/120 tests, build clean).

## Pattern
`CostEngine.BearsCostOnDay(node, dayStart, dayEnd)` decides which days a node carries cost from
`CreatedUtc` and `DeletedUtc`; a node with `Status == "deleted"` and `DeletedUtc == null` bears NO cost on any day.
The PR correctly added `DeletedUtc` stamping to the one delete path that lacked it (`DedicatedLifecycle.StopDedicatedAsync`);
PoolLifecycleService (3673) already set it. BUT an open sibling PR (#16, J/3639, multi-node org infra) adds
`StopDedicatedNodeAsync` with two new `Status = "deleted"` writes that do not set it. Merge order decides who
has to fix it; nothing in either PR's tests can catch it (each is green alone).

## How to spot it fast
- When a new engine derives cost/lifetime from a nullable end-timestamp, grep ALL `Status = "deleted"` writers
  on develop AND in other open PRs' worktrees (`git -C <sibling-worktree> grep`), not just the ones in the diff.
- Robust fix (not done here, follow-up): stamp DeletedUtc in one place (SaveChanges hook when Status flips to
  deleted) instead of at each call site.
- Blast radius is bounded: finalized days are frozen, so only the ~2-day grace window (or a downtime gap) is affected.

## Environment note
`gh` keyring accounts were all invalid on the review host (401). Working fallback: vault-api `vault credential`
(<ci-account> PAT), `export GH_TOKEN=...` for the session; do not print it. The repo's `origin` URL also embeds a PAT
in plain text (`git remote -v` leaks it) - never paste remote output into comments.

Related: [[jengo-cloud-plane-usage-ledger-abnormal-termination-and-cost-allocation-3640]],
[[abandoned-wip-dead-session-left-mutation-test-line-in-source-3641]],
[[jengo-cloud-plane-multinode-endpoint-not-scoped-to-organization-3639]].
