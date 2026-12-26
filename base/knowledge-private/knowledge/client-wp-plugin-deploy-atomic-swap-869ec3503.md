---
title: Non-atomic FTP plugin deploy causes transient "Class not found" 500s — fixed via stage-then-rename swap
source: a client-platform task 869ec3503 (PR #755)
type: pattern
date_integrated: 2026-07-31
tags: [deploy, ftp, wordpress, race-condition, atomicity, a client-platform]
relevance_to_jengo: reusable diagnosis + fix pattern for any file-by-file deploy script Jengo touches; also documents which of several similarly-named scripts is actually live in a client-platform
---

# Non-atomic FTP plugin deploy causes transient "Class not found" 500s

## Core Claims
1. A deploy script that uploads a live-serving directory file-by-file (via a loop
   of individual `STOR` commands) is never atomic, even if every individual file
   transfer succeeds — a request served mid-upload can observe a directory in a
   half-old/half-new state.
2. This becomes a concrete, user-visible bug specifically when the served code
   resolves dependencies lazily and repeatedly at request time (e.g. a
   `file_exists()`-based autoloader), rather than loading everything once at
   process start. The failure signature is: multiple *different* fatal errors
   (different missing classes) within a few seconds of each other, from the
   same request/IP, self-resolving on retry, never reproducible outside an
   active deploy window.
3. The fix (Option 1 of 3 proposed — atomic deploy, resilient autoloader retry,
   precompiled classmap) is a stage-then-swap pattern: upload the full new
   version into a fresh sibling directory, verify the upload is complete, then
   bring it live via directory `rename()` (a single directory-entry update)
   instead of in-place file overwrites. A live request then only ever sees the
   complete old version or the complete new version, never a mix.
4. Plain FTP (`ftplib`) has no atomic "swap two directories" primitive, so the
   swap needs two renames (old live → backup name, staged → live). This
   narrows the race window from "the entire multi-second upload" down to "the
   gap between two near-instant metadata operations," not to literally zero —
   but that's the same tradeoff the task's own proposed fix accepted.

## Key Concepts
- **Repo root vs. build-agent-clone drift**: `a client-platform` has THREE
  scripts that all look like "the" WordPress deploy script: `deploy-wordpress.py`
  (repo root, git-tracked, actually wired into `build-agent.py`'s `DEPLOY_WP`
  and `scheduled-deploy.py` — this is the live one), `deploy-wordpress-ftp.py`,
  and `deploy-wordpress-plugin.py` (both present but not referenced by any
  automation entry point — dead alternates, likely earlier iterations kept
  around). Before touching WP-deploy behavior in this repo, `grep -rn
  "deploy-wordpress"` across `build-agent.py` / `scheduled-deploy.py` to
  confirm which file is actually executed — editing a dead alternate produces
  a PR that looks correct and changes nothing live.
- **Stage-then-rename swap**: upload to `<name>-staging-<timestamp>`, verify
  local file count == uploaded file count (fail loud, abort swap, live
  untouched on mismatch), then `rename(live, live+"-prev-"+timestamp)` followed
  by `rename(staging, live)`.
- **File-count verification is client-side, not server-side**: counting
  `upload_directory()`'s return value only catches transfers that raised an
  exception (e.g. `storbinary` failing on a broken connection) — it would NOT
  catch a server that silently accepted a `STOR` and then didn't persist the
  file. That's an accepted, lower-probability gap; this task's fix targets the
  documented failure mode (an in-place multi-second write window), not every
  theoretically possible FTP failure mode.

## Key Relations
- Non-atomic deploy + live file_exists()-based autoloader → transient
  "Class not found" fatals, one per class touched during the vulnerable window.
- Deploy running on shared hosting via plain FTP (no SSH, no atomic release
  directories like Capistrano/Docker) → rename-based staging is the practical
  atomicity primitive available, not a full blue/green deploy.
- This repo already has ONE precedent for exactly this class of fix:
  `deploy-test.py` commit `34c3802f` (2026-07-10, task era before 869ec3503)
  made the *backend* zip-based deploy fail-loud with hash verification and a
  cross-pipeline lock, for a related but distinct incident (corrupt/locked zip
  silently reported as success). Both fixes share the same underlying lesson:
  "the deploy script exiting 0 / uploading N files" is not proof the live
  artifact is correct or complete — verify explicitly, fail loud on mismatch.

## Architecture / Mechanism
`deploy-wordpress.py::deploy()` connects once via FTP, then for the plugin
step now calls `_deploy_plugin_atomic(ftp, plugins_path)` instead of uploading
directly into `a client-insights/`. That helper: `mkd` a timestamped staging
dir → `upload_directory()` into it → compare returned count against a fresh
local walk (`_count_local_files`, mirroring `upload_directory`'s own
skip-filters) → raise `RuntimeError` (caught by `deploy()`, which logs ERROR
and returns False, leaving the live plugin untouched) on any shortfall →
otherwise `rename()` old live dir to a `-prev-<timestamp>` backup (skipped if
no live dir exists yet — first deploy) → `rename()` staging dir onto the live
path.

## Implications for Jengo
- When diagnosing "intermittent 500s only during deploys, self-resolving,
  never reproducible on demand," check whether the deploy mechanism writes
  file-by-file into a live-serving path AND whether the served code resolves
  dependencies per-request (autoloaders, dynamic includes, hot-reloaded
  config) rather than once at boot. That combination is the fingerprint.
- When a repo has multiple similarly-named deploy/ops scripts, always trace
  which one is actually wired into the scheduled/automated entry point before
  editing — grep the orchestrator (`build-agent.py`-style script), don't
  assume by filename or "looks newest."
- The stage-then-rename pattern generalizes beyond WordPress: any FTP/SFTP or
  shared-filesystem deploy without an atomic release mechanism can adopt it.
  SSH-based deploys with a real filesystem (as opposed to plain FTP) can do it
  in ONE rename if the target name doesn't need to be preserved as a backup.

## Connections to Existing Knowledge
- Companion incident, same repo, same deploy-hardening lineage: `deploy-test.py`
  hash-verification + cross-pipeline lock fix (commit `34c3802f`, task era
  around 2026-07-10) — see `jengo-registry-machine/pr-dependencies.md` history
  and `AGENT_PROGRESS.md` in `a client-platform` for the incident writeup.
- Relates to the general "deploys never overwrite live data + verified
  backups" zero-tolerance rule (Rule 13 in `ZERO_TOLERANCE_RULES.md`) — this
  fix is that rule's atomicity half applied to a WordPress plugin directory
  rather than a database.

## Actionable Takeaways
- Add "verify staged upload count before swap, never write in place" to the
  mental checklist whenever writing or reviewing a deploy script for any
  live-serving directory, not just this one.
- Theme deploy and the `simple-translation-manager` plugin deploy in the same
  `deploy-wordpress.py` file still use the old in-place `upload_directory()`
  path — same class of risk in principle, deliberately left out of task
  869ec3503's scope because the specific diagnosed incident was a client-insights
  plugin classes specifically. Flag if a future task reports similar
  transient errors originating from the theme or STM plugin during a deploy
  window.
