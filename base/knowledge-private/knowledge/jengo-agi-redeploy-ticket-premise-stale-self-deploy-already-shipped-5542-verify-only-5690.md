---
title: A "redeploy jengo-agi by hand" ticket can be half wrong - self-deploy had already shipped one of its two features, and ships the other by itself after the 6h throttle (task 5690)
source: JengoWork task 5690 (board 1, jengo-agi, BACKLOG refinement), 2026-10-17
type: pattern
date_integrated: 2026-10-17
tags: [jengo-agi, self-deploy, refinement, stale-premise, throttle, orchestrator-deploy-rule]
relevance_to_jengo: before spec'ing or running any "restart the orchestrator" ticket, read self-deploy-state.json - the claimed gap may be smaller than written and the manual kill procedure unnecessary
---

# Redeploy ticket whose premise was half stale

## What happened

- Task 5690 said the live orchestrator "predates both" 5542 (TL;DR comment leads, PR #278) and 5584 (Jev cooldown, PR #279) and prescribed a manual kill (port-8199 owner PID, `schtasks /run`) in a quiet window.
- Evidence read in the refinement session (17-10 00:30):
  - `C:\deployed\jengo-agi\self-deploy-state.json`: DeployedCommitSha d2305b1 (= PR #278, 5542), v0.2.45, LastDeploySuccessUtc 16-10 17:40Z. Process on 8199 started 19:40 local. So 5542 was already live; TL;DR-led comments had been posted since (5661, 5664, 5669, 5683).
  - Only d607cb71 (5584) and 34dd4df (watchdog prompt) were pending. `SelfDeploy` in appsettings.json: Enabled, 30-min check, ThrottleHours 6, MaxDrainHours 2.
  - Next eligible attempt = LastDeployAttemptUtc + 6h = 23:38:51Z = 01:38 local. The drain closes the new-agent gate and waits for zero running agents; it never kills.
- Resolution: rewrote the ticket as a verify-only task (deployed SHA ancestry, new StartTime, health 200, Jev section still in appsettings.Local.json), explicitly no manual restart, scores value 8 / effort 1 / urgency 5 / risk 5, intent_confidence 95 (pre-seeded) -> 75.

## Reusable rules

1. For any "is it live yet" or "restart the orchestrator" ticket: `self-deploy-state.json` + `git merge-base --is-ancestor <sha> <DeployedCommitSha>` first, per feature. A ticket written from a merge list can overstate the gap.
2. Compute the next self-deploy window from LastDeployAttemptUtc + ThrottleHours before proposing a manual kill; if it is only hours away the manual path buys little and costs every in-flight run.
3. An agent session must not wait for the deploy (drain needs zero agents) and must not restart the orchestrator itself (kills its own session, and the orchestrator-deploy rule needs the owner's explicit go). Park with the next eligible time and let a later dispatch verify.
4. A pre-seeded intent_confidence on a backlog task is the author's number, not this session's; rescoping the ticket is a reason to lower it.

## Connections

- [[jengo-agi-self-deploy-worktree-head-zero-filled-after-bugcheck-burns-throttle-5024]] - same state file, failure mode when the throttle is burned by aborted attempts.
- [[blocked-on-deploy-pending-condition-does-not-self-unblock-465-799]] - verify the deployed SHA instead of trusting a comment's prediction.
