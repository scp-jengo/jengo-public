---
title: "jengo-registry-machine (and jengo-knowledge-owner): master/main split-brain, 1000+ commits diverged"
source: JengoWork task 3913 refinement session
type: discovery
date_integrated: 2026-09-22
tags: [git, shared-repo, branch-drift, registry, infra]
relevance_to_jengo: A shared meta-repo every concurrent session reads/writes for live operational state (worktree pool, service registry) has been silently forking into two branches with genuinely different content - reading the wrong one gives a session stale or outright wrong data with zero error.
---

# jengo-registry-machine master/main split-brain

## Core Claims
1. `jengo-registry-machine`'s ambient local checkout at `<jengo-root>/jengo-registry-machine` was on `master`, while GitHub's default branch is `main` (`origin/HEAD -> origin/main`).
2. The two branches are not lightly out of sync: `master` has ~1100 commits not on `main`; `main` has ~111 commits not on `master` (measured 2026-09-22).
3. Concrete, live-relevant consequence found this session: one `services-registry.json` entry said `"status": "running"` on `main`, with zero mention of a known outage - while `master` had it documented correctly, including a whole extra host entry that doesn't exist on `main` at all.
4. `jengo-knowledge-owner` (the the owner-inbox repo) has the same shape of split: `master` 803 commits ahead of `main`, `main` only 2 ahead of `master`. Likely the same root cause hitting more than one shared meta-repo.

## Key Concepts
- **Split-brain via checkout inertia**: any session that reuses an EXISTING local clone inherits whatever branch that clone happened to be on. A fresh clone/worktree defaults to GitHub's default branch (`main`, per `origin/HEAD`). If one cohort of sessions keeps reusing an old `master`-checked-out clone while another cohort creates fresh `main`-tracking checkouts, the two cohorts silently commit to different branches with no error, no warning, and no reconciliation - each branch's history looks completely normal in isolation.
- This is a larger-scale, same-mechanism recurrence of the already-documented `master-branch-retirement-post-unification-drift.md` incident (jengo-system-private, 5 days of drift) - except here the divergence is 1100 commits deep and has apparently been accumulating far longer, and it hit the registry repo whose whole job is being the fleet's shared source of truth.

## Implications for Jengo
- Before trusting `services-registry.json` (or any file in `jengo-registry-machine`) as ground truth, check `git branch --show-current` in whatever checkout you're reading it from, and compare against `git remote show origin`'s `HEAD branch`. Do not assume the ambient checkout is on the canonical branch.
- A live-verifiable fact (a curl/nslookup result, a service status) beats whatever either branch's registry file claims - this session's live check contradicted `main`'s stale "running" status and confirmed `master`'s data was the accurate one.
- Do NOT attempt to reconcile 800-1100 commits of divergence solo mid-task - the risk of a bad merge corrupting live operational state (worktree pool entries other sessions depend on) is too high for an unplanned fix. Port only the SPECIFIC fact you needed and verified live onto both branches (small, surgical, low-risk), then flag the larger reconciliation decision to the owner via inbox rather than attempting it silently.

## Connections to Existing Knowledge
- Same root-cause family as the `master-branch-retirement-post-unification-drift.md` incident (jengo-system-private, 2026-07-21, 869e4txk2) - that one was caught after 5 days; this one appears to have run far longer and across at least two repos.
- Surfaced while refining `chatgpt-plugin-tasks-target-native-mcp-connector-not-legacy-manifest-3913.md` (same session) - the stale-`repository`-field finding in that doc led directly to discovering this larger branch split.
- Flagged to the owner: `jengo-knowledge-owner/inbox/for-the owner.md`, entry `2026-09-22 18:05`.

## Actionable Takeaways
- Any session working in `jengo-registry-machine` or `jengo-knowledge-owner` should sanity-check its branch against `origin/HEAD` before trusting the file it just read, until a human resolves which branch is canonical and merges/retires the other.
- This is worth a JengoWork ticket (or a direct human decision) to properly reconcile - not something to fix opportunistically inside an unrelated task again.
