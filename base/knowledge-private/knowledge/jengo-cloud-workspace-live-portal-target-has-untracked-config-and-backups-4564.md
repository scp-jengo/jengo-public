---
title: C:\jengo-portal (live deploy target) is littered with untracked config and manual backup files a deploy-sync script must not touch
source: task 4564 (Add automated deploy-sync script for jengo-cloud-workspace portal), refinement session
type: discovery
date_integrated: 2026-09-29
tags: [jengo-cloud-workspace, deploy, portal, ops-pattern]
relevance_to_jengo: any future work that writes to or scripts C:\jengo-portal must treat it as a live directory with real state, not a clean mirror of the repo's portal/ folder
---

# C:\jengo-portal has untracked config and manual-backup cruft that must survive any deploy script

## Core Claims

1. `C:\jengo-portal` (live deploy target, this machine, see the dev-server-is-localhost note) contains real, untracked, load-bearing files that do not exist in the `jengo-cloud-workspace` git repo at all: `provisioner-config.json` (the live config; only `provisioner-config.example.json` is tracked), an `audit/` directory, and a `downloads/` directory.
2. It also contains dozens of manual `*.bak-YYYYMMDD-<label>*` files (`admin.html.bak-*`, `provisioner.js.bak-*`, `router.js.bak-*`, `server.js.bak-*`, `index.html.bak-*`, `provisioner-config.json.bak-*`) — visible, dated evidence of the ad-hoc manual-copy deploy process this task (4564) exists to replace. These are not tracked in git either.
3. Confirmed via a direct `git ls-files portal/` vs. live-directory `ls` comparison during refinement of task 4564 (2026-09-29) — not inferred from documentation.

## Key Concepts

- A future deploy-sync script (or ANY future automation touching `C:\jengo-portal`) must be strictly **additive/overwrite-only on git-tracked files**, never a mirror/delete-sync — a `robocopy /MIR` or `rsync --delete` style approach would silently destroy live config and secrets that have no source-of-truth copy anywhere else.
- Never let a sync copy `*.example.*` files over their real counterpart (e.g. `provisioner-config.example.json` must never land on top of `provisioner-config.json`).

## Implications for Jengo

- When implementing task 4564's deploy-sync script, this is a concrete hazard to guard against (already encoded as explicit Done-when items on the refined ticket): the script's own tests should assert these named live-only files are still present and unchanged after a run.
- Any other future tooling that reads or writes `C:\jengo-portal` directly (not just this deploy script) should assume it is NOT a clean checkout — treat it as a live server directory with real accumulated state.

## Connections to Existing Knowledge

- `jengo-cloud-workspace-stale-manual-deploy-outage-4471.md` — the outage this task is the direct follow-up fix for; that note covers the *missing-file* half of the problem, this one covers the *don't-delete-live-state* half.
- the dev-server-is-localhost note — this machine is the live deploy target itself, no SSH hop needed to verify any of this.

## Actionable Takeaways

- Task 4564 refined with this constraint built into its Done-when list (value=21, effort=3, risk=20, intent_confidence=85%).
