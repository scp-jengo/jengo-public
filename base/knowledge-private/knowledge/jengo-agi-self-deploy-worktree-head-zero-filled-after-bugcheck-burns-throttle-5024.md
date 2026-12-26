---
title: jengo-agi self-deploy dead for a day - its isolated worktree HEAD was zero-filled by a bugcheck, every attempt aborted and burned the 6h throttle
source: watchdog-5024 (Automate the testing lane), 2026-10-13
type: discovery
date_integrated: 2026-10-13
tags: [jengo-agi, self-deploy, git-corruption, zero-fill, bugcheck, throttle, watchdog]
relevance_to_jengo: a PR can be MERGED, correct and approved while the one mechanism that ships it (jengo-agi's own self-deploy) has been silently failing for a day; the only trace is logs/self-deploy.log
---

# jengo-agi self-deploy: zero-filled worktree HEAD after a crash

## What happened

- Task 5024 (automated testing lane): TaskManager #284 went live (build 455), jengo-agi #253 merged to develop (cbd4a63) - but the deployed jengo-agi stayed on v0.2.39 / eaf6f1f.
- `C:\deployed\jengo-agi\logs\self-deploy.log` showed the cause:
  `2026-10-12T20:39:47Z starting deploy for aa06db2` (no "helper launched" ever) then
  `2026-10-13T03:02:50Z` and `2026-10-13T10:31:28Z`: `ERROR could not prepare isolated self-deploy worktree - aborting this attempt`.
- System event log: unclean reboot (event 41, bugcheck) at 22:39:42 server time on 2026-10-12 - the same minute the deploy was running `git checkout --detach` in `<jengo-root>-agi-selfdeploy`.
- `<jengo-root>-agi\.git\worktrees\jengo-agi-selfdeploy\HEAD` was 41 bytes of NUL (zero-filled, correct length). `git rev-parse --is-inside-work-tree` in the worktree then fails with `fatal: not a git repository: (NULL)`, so `EnsureWorkTreeAsync` returns false ("exists but is not a valid git worktree") - and that branch only writes to ILogger, which has no stdout redirect on the server, so the file log shows just the generic abort line.
- Each failed attempt sets `LastDeployAttemptUtc` (`SelfDeployService.CheckAndDeployAsync`, before `DeployAsync`) so the 6h `ThrottleHours` is consumed even though nothing was built. Net: >14h of no deploy while the gate was closed during each drain.

## Fix applied (no code change)

1. Backed up the worktree metadata dir, wrote the SHA from the sibling `ORIG_HEAD` into the zeroed `HEAD` (detached). `git status` clean, index intact.
2. Rehearsed the deploy's own git steps in that worktree (`reset --hard HEAD`, `checkout --detach <sha>`, `reset --hard <sha>`): clean.
3. Rewound `LastDeployAttemptUtc` in `C:\deployed\jengo-agi\self-deploy-state.json` (backup `.bak-throttle-20261013-5024` next to it) so the next 30-min check deploys. Only done because the owner had given an explicit go to deploy #253 that same day.

## Gotchas

- `git fsck --connectivity-only` printed "failed to parse commit ... from object database for commit-graph" for two SHAs: stale commit-graph entries from the crash, harmless. The real test is `git rev-list --objects origin/develop >/dev/null` (passed).
- Scan all worktrees for the signature in one go: first byte of each `.git/worktrees/*/HEAD` is NUL. Only the self-deploy one was hit (1 of 39).
- NEVER wait for the deploy to finish from inside an agent session: the drain waits for `RunningAgentCount == 0` (never force-kills), so the waiting session would block the deploy until the 2h MaxDrainHours cap. Fix, post, exit.

## Hardening that would remove the class (not done - merging jengo-agi self-deploys, needs the owner's go)

- In `EnsureWorkTreeAsync`: when the dir exists but `rev-parse` fails, `git worktree prune`, delete the dir and `worktree add` again instead of returning false (the dir is a pure build staging area, `clean -fdx` already wipes it every deploy).
- Write that failure branch to `AppendToLog` too.
- Do not set `LastDeployAttemptUtc` for failures before the build starts (worktree prep), or record a separate backoff.

## Connections

- [[buildagent-git-metadata-zero-fill-corruption-silent-deploy-failure]] - same crash signature on the a client buildagent (config/index/ref zero-filled); there the object DB was clean too.
- [[recurring-bsod-0x1a-virtio-daily-escalation-20260915]] and the dev-server bugcheck memory - the crash source; any deploy-in-flight at crash time can leave zero-filled git metadata.
- [[backlog-already-shipped-check-needs-deploy-verify-not-just-merge-3735]] and [[blocked-on-deploy-pending-condition-does-not-self-unblock-465-799]] - "merged is not live": check `self-deploy-state.json` DeployedCommitSha against the merge commit.
