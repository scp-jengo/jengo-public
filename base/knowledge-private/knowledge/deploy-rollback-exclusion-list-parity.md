---
title: Deploy rollback scripts need exclusion-list parity across every phase, not just the swap
source: whatsappbridge task 869edf3na (PR #47 review, commit 4c0373f → 7af5a09)
type: pattern
date_integrated: 2026-08-04
tags: [deploy, rollback, backup, data-loss, code-review, ops-pattern]
relevance_to_jengo: Jengo builds and reviews backup/rollback deploy scripts across many client repos (a client, SEO God, WhatsApp Bridge, jengo-agi). This is a specific, checkable shape of the general "deploys must never overwrite live data" rule (Zero-Tolerance Rule 13).
---

# Deploy rollback scripts need exclusion-list parity across every phase

## Core Claims

1. When a deploy script defines a list of "server-only" files that must survive any deploy
   (a live database, secrets/config files), that exclusion list must be applied to **every**
   phase that touches those directories — swap, backup, AND rollback — not just the swap.
2. A rollback path is exactly the place a partial exclusion list causes silent data loss,
   because rollback's whole job is "restore an older snapshot over the live directory" —
   the one operation where forgetting to protect the server-only files means overwriting
   fresh live data (e.g. messages received during the deploy window) with a stale backup.
3. This class of bug is easy to introduce because the swap phase (the "happy path") is
   usually reviewed/tested first and gets the exclusion right; backup and rollback (the
   "only matters when something goes wrong" paths) are added later, by analogy, and it's
   easy to copy the delete/restore logic without re-copying the exclusion filter.

## Key Concepts

- **Exclusion-list parity**: the same set of protected filenames must be threaded through
  every code path that deletes-and-replaces a directory (swap-in, backup, restore), not
  just the primary one.
- **Robocopy `/XF`**: excludes named files from both `robocopy` copy operations (used for
  both backup capture and rollback restore in PowerShell-based deploy helpers) — the
  in-process `Where-Object { $_.Name -notcontains ... }` filter used for the swap's delete
  step needs a `/XF`-equivalent applied to any robocopy-based backup/restore step too.

## Architecture / Mechanism

Concretely, in `deploy/remote_helpers.ps1` (WhatsApp Bridge):
- `Invoke-SwapBackend` correctly excluded `$ExcludeNames` (the live DB + secrets files)
  from the delete-before-move step.
- `Invoke-Backup` used `robocopy $BackendLiveDir $BackupDir /E ...` with **no** exclusion —
  it captured the DB into the backup snapshot.
- `Invoke-Rollback` deleted live files with **no** exclusion, then `robocopy`'d the backup
  (including the captured, now-stale DB) back over the live directory — silently
  overwriting the live DB with the pre-deploy snapshot on any automatic rollback.

Fix: add the same `-Where-Object`/`/XF $ExcludeNames` filter to the backup's robocopy call
AND to both the delete step and the restore robocopy call inside rollback.

A second, related gap in the same review: `deploy/deploy.py`'s automatic-rollback trigger
only fired on a `SmokeCheckFailed` (post-deploy check failure) — but if the backend had
already been swapped live and a *later* step (frontend upload) failed with a different
exception type (`DeployAborted`), the script exited via the top-level handler with **no**
rollback at all, leaving an unverified live backend swap standing. Fix: track a
`live_state_changed` flag, set once any live directory has actually been swapped, and
route ANY failure after that point (regardless of exception type) through the same
rollback + post-rollback smoke-recheck path.

## Implications for Jengo

When building or reviewing ANY backup+rollback deploy script:
1. Find the "protected/excluded files" list (DB, secrets, server-only config).
2. Grep every phase that deletes-then-restores a live directory (swap, backup, rollback,
   and any prune/cleanup step) and confirm the SAME list is applied in each one — not just
   the swap.
3. Separately, find every exception type that can be raised AFTER a live swap has already
   happened, and confirm the rollback trigger catches all of them, not just the "expected"
   one (e.g. a post-deploy smoke-check failure) — a later-stage upload/validation failure
   is just as capable of leaving an unverified live change standing.

## Connections to Existing Knowledge

- Zero-Tolerance Rule 13 ("Deploys never overwrite live data + verified backups") — this
  pattern is a specific, mechanically-checkable instance of that rule: verify backup by
  *content* (does it capture what it shouldn't?) and verify rollback by *content* (does it
  restore what it shouldn't?), not just by "a backup step exists."
- `knowledge/a client-insights-prod-migration-dry-run-first-policy.md` — same family of
  "don't trust a deploy/migration script's self-description, verify the actual write path."

## Actionable Takeaways

- When reviewing a PR that adds/changes a rollback path, explicitly diff the exclusion
  list used in each phase function against each other — don't just check that an
  exclusion list exists somewhere in the file.
- When reviewing exception-handling around a multi-step deploy (build → upload → swap →
  swap → smoke-check), draw the "has anything live been mutated yet?" boundary explicitly
  and confirm every failure path past that boundary triggers rollback, regardless of which
  exception class raised it.
