---
title: Task 3671 (shared Linux pool-node image) was merged and released 25 days before the unstick sweep reset it to todo - proving it, and the read-only live evidence recipe
source: JengoWork board 31 task 3671, TODO dispatch 2026-10-13; <github-org>/jengo-cloud-workspace PR #67
type: pattern
level: 2
date_integrated: 2026-10-13
tags: [jengo-cloud-workspace, shared-pool, unstick-sweep, merged-pr-short-circuit, live-evidence, board-31, status-lag]
relevance_to_jengo: Any task that the "Unstick-sweep" reset to todo with "no PR evidence" - and any board-31 verification that needs proof a node image really ran on a server without cloud credentials.
---

# What happened
3671 and 3672 were `busy` since 2026-09-18 ("GESTART", built as one vertical slice). The 2026-10-13 unstick
sweep (comment signed under the owner's name, "all boards") reset both to `todo`: "nearly 4 weeks without PR,
comment or activity ... no PR evidence, so fresh start". That was wrong. The slice had shipped the same day:
workspace PR #67 (`task/3671-3672-pool`, title `[3671/3672]`) merged 2026-09-18 12:28Z, plane PR #7 (3672)
merged, and the workspace tags v0.3.0-v0.4.1 all contain the merge. Downstream 3673 and 3903 were already
`done`. The 3673 note (`jengo-cloud-workspace-pool-slot-release-and-scale-down-3673.md`) had already warned
"3671/3672 were still busy though merged and released: trust gh pr list + git log over the status field".

Lesson: a "no activity for N weeks" sweep keys on the task's comments/status, which a vertical slice that never
posted a final comment leaves empty. The PR does exist and `gh pr list --search 3671 --state all` finds it
(one search hit, merged). Run that, and `git tag --contains <merge sha>`, BEFORE any fresh-start work.
A combined PR title with two ids (`[3671/3672]`) is findable by either id.

# Cheap proof recipe (no code, ~6 calls)
1. `gh pr list --repo <github-org>/jengo-cloud-workspace --state all --search "<id>"` (needs the <ci-account> token,
   vault; the ambient GH_TOKEN is <ambient-account> and sees nothing: silent `[]` / 404).
2. `git log --all --grep <id>` and `git tag --contains <sha>`; `git log origin/develop -- <files>` for later
   edits (here only additive: 3673, git identity, language flag), so no silent reversal.
3. Read the merged scripts against each Done-when item; `bash -n` every script, `node --check` the gate;
   run `node --test` for the touched area in a throwaway `git worktree add --detach` (remove it afterwards).
4. Check the sibling/downstream task statuses (done/todo) and whether they were reset by the same sweep.

# Live evidence without credentials (dev server hosts the live portal)
- `C:\jengo-portal\<node>-provision.log` is the provisioner CLI output for a node (server type, IP, DNS,
  `node_mode`). `provisioner-stdout.log` holds the plane's calls: `[pool cloud-plane] user <name> (<email>, free)
  op pool-2: {"ok":true,...,"diskGb":3}` is proof the image's `pool-adduser` ran on a real server. The earlier
  `adduser ... FOUT: Command failed: ssh` lines every ~22 s are just the node still booting (cloud-init), not a bug.
- `curl https://<node-host>/` giving "Could not resolve host" means the node was deleted (scale-down or
  hand teardown); it is a 1-call liveness check for a pool node.
- Redact `token|secret|password|key` values before printing any provisioner log line.

# Side findings
- `portal/test/budget.test.js` "budgetAllows: geen budget is fail closed" is stale since 1160's fail-open
  default (commit 925fe8b): portal `npm test` is 364/365 on develop. Filed as task 5470 (not part of 3671).
- Pool disk is `fallocate`d per user (3 GB free / 15 GB paid), so users per machine is bounded by disk, not
  only CPU/RAM. Input for the capacity-tuning task 3674.
- Route used: `todo -> busy -> comment -> review` (todo->testing, todo->review, busy->testing all 403; see
  `jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789.md`).

Related: [[jengo-cloud-workspace-pool-slot-release-and-scale-down-3673]],
[[jengo-cloud-workspace-pool-heartbeat-3903-argv-token-execfilesync-error-and-preload-stub-smoke]].
