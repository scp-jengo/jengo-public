---
title: Branch-reconciliation task 3290 (jengo-live-meeting) — verify an ops/deploy-snapshot branch against the LIVE dev server filesystem, not just git
source: JengoWork task 3290, 2026-09-11
type: pattern
date_integrated: 2026-09-11
tags: [branch-reconciliation, git, jengo-live-meeting, dev-server, ops, watchdog]
relevance_to_jengo: this orchestration host IS the dev server most repos deploy to — for an ops/deploy-snapshot branch, that's a live oracle a plain git diff can't give you
---

# Branch-reconciliation: verify an ops-snapshot branch against the live dev server, not just git history

## Core Claims

1. `sync/deployed-state-2026-08-28` (jengo-live-meeting, 2 commits ahead / 23 behind
   master) looked like classic "at-risk orphaned work" per the branch-reconciliation
   scanner's signature, but was fully resolvable as **Supersede** with zero PR.
2. The branch's app-code files (`server.js`, `public/index.html`, `lib/drafts.js`,
   `lib/command-guard.js`, `deploy_update.py`, `package.json`/`-lock`) were confirmed
   superseded the standard way: diffing merge-base→branch vs merge-base→master showed
   master had already re-added/evolved the identical functions through normal PRs
   (`command-guard.js` and `deploy_update.py` came back byte-identical).
3. The branch's `ops/` folder (`watchdog.ps1`, `services.json`, `run-server.cmd`) — a
   one-time "sync deployed state" snapshot of dev-server config — could NOT be verified
   the same way, because master never had an `ops/` directory at all. Comparing against
   git alone would have wrongly suggested this was genuinely orphaned, unique work.
4. This orchestration host **is** the dev server the branch snapshotted (<dev-server-ip>,
   per [[dev-server-ip-is-localhost]]). Reading the live files directly
   (`C:/ops/watchdog/services.json`, `C:/ops/watchdog/watchdog.ps1`,
   `C:/meeting/run-server.cmd`, and the live `Jengo-Meeting-Server` scheduled task via
   `schtasks.exe /Query`) showed the branch's ops/ snapshot is a strict, byte-identical
   PREFIX of what's live now — the real watchdog has since grown to monitor 4 services
   (jengo-live-meeting, sinema, jengo-agi, lango) instead of the branch's 2.

## Key Relations

- A branch's ahead/behind-vs-git-history status only proves what git knows. When the
  content is itself a snapshot of *external* state (server config, deployed files), the
  authoritative comparison target is that external state, not another git ref.
- `git ls-tree -r origin/master --name-only | grep <dirname>` returning nothing does NOT
  mean the content is orphaned — it can mean the corresponding real-world artifact was
  simply never tracked in THIS repo (or any repo) in the first place, and moved on
  independently of git entirely.

## Implications for Jengo

- For any branch-reconciliation task where the diverged files look like ops/deploy
  artifacts (paths like `ops/`, `deploy_*`, `*.cmd`, `*watchdog*`, `services.json`) rather
  than application source: before concluding "unique, must merge," check whether the
  content corresponds to something live on THIS host's filesystem (`C:/ops/`, a named
  scheduled task via `schtasks.exe /Query /TN <name> /FO LIST /V` — use
  `MSYS_NO_PATHCONV=1` prefix, plain `/Query` gets mis-expanded as a path by Git Bash) and
  diff byte-for-byte. A live file that's a superset of the branch's version is conclusive
  Supersede evidence with no PR needed.
- Separate, out-of-scope finding worth someone eventually acting on: `C:/ops/watchdog/`
  now monitors 4 services including jengo-agi itself, but is not tracked in ANY git repo —
  only ad-hoc `.bak-<date>-<label>` copies sit next to the live files. This is a real
  single-point-of-failure gap (no history, no rollback, no second copy off this host) but
  fixing it wasn't in scope for a single-branch reconciliation task; flagged in the task
  comment for visibility rather than acted on.

## Connections to Existing Knowledge

- [[backlog-reconcile-ticket-vs-code-execute-directly-not-spec-3004]] — the general
  "resolve directly, don't spec it" pattern this task followed.
- [[jengo-desktop-squash-merge-branch-reconciliation-false-positive-3173]] — sibling
  false-positive class (squash-merge severs ancestry); this is a different false-positive
  class (content moved to untracked live state, never referenced by any git ref at all).
- [[branch-reconciliation-resolved-inline-backlog-plus-cherry-pick-obsolescence-3171]] —
  same task family, same score-gate mechanics (this session hit `review_confidence`
  missing for the `testing`-lane gate, one repair-then-retry cleared it).
- [[dev-server-ip-is-localhost]] — the fact this orchestration host doubles as
  the dev server, which is what made the live-filesystem check possible at all.

## Actionable Takeaways

- Add "check the live dev-server filesystem, not just git" as an explicit step in the
  branch-reconciliation task instructions whenever the diverged files match an ops/deploy
  naming pattern — saves a session from either wrongly merging a stale ops snapshot or
  wrongly needing-input on ambiguous-looking file additions.
