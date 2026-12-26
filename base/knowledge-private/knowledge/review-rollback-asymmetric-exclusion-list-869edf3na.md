---
title: Deploy rollback silently loses live data via an asymmetric exclusion-list + an uncaught mid-upload exception
source: task 869edf3na / PR #47 (owner/whatsappbridge), code review, 2026-08-04
type: pattern
date_integrated: 2026-08-04
tags: [deploy, rollback, code-review, data-loss, exception-handling, checklist-pattern]
relevance_to_jengo: Jengo reviews and writes deploy scripts across ~10 repos; this is a generalizable defect class in any "gate + rollback" deploy hardening task, not specific to WhatsApp Bridge
---

# Deploy rollback silently loses live data via an asymmetric exclusion-list + an uncaught mid-upload exception

## Core Claims

1. An "excluded files" list (server-only secrets/DB) that is honored on the FORWARD deploy path
   (upload/swap) is not automatically honored on the BACKUP/ROLLBACK path — these are usually
   separate functions or scripts, each needs its own filter, and nothing forces them to agree.
2. A rollback-triggering try/except that only wraps the post-deploy "smoke check" calls, not the
   whole post-backup sequence, leaves any exception type raised during upload/swap (after some
   component has already been swapped live) unrolled-back and unverified.
3. Both gaps are invisible to a diff read that checks each function in isolation against its own
   stated purpose — `Invoke-SwapBackend` correctly excludes secrets/DB, so a reviewer who stops
   there concludes the exclusion is "handled"; the docstring on the exception class asserting
   "nothing has been touched" is taken as true rather than re-verified against every call site
   that can actually raise it.

## Key Concepts

- **Forward-path exclusion vs. backup/rollback-path exclusion**: two structurally similar but
  functionally independent code paths that both touch the same live directory. A fix or
  correctness property on one does not transfer to the other without an explicit shared
  implementation (a single filtered helper both paths call) or an explicit test that exercises
  both.
- **Exception-type-scoped rollback**: wrapping only ONE exception type (`SmokeCheckFailed`) in
  the rollback try/except, while a DIFFERENT exception type (`DeployAborted`) raised by an
  earlier-but-still-post-backup step (upload verification) escapes that block entirely and hits
  a top-level handler with no rollback logic at all.

## Architecture / Mechanism

Concretely, in this PR:
- `remote_helpers.ps1`'s `Invoke-SwapBackend` deletes the live backend dir but explicitly skips
  `$ExcludeNames` (the live SQLite DB, secrets) — correct.
- `Invoke-Backup` (called once, before any swap) runs an UNFILTERED `robocopy` of the live dir
  into the backup folder — this captures the DB too, which is harmless by itself.
- `Invoke-Rollback` deletes the ENTIRE live backend dir (no `$ExcludeNames` filter this time)
  then robocopies the full backup back in — this OVERWRITES the current live DB with the
  pre-deploy snapshot, discarding any writes since backup. For a message-durability service,
  this is real data loss triggered automatically, with no human in the loop, by design (that's
  the whole point of an auto-rollback gate).
- Separately, `deploy.py`'s `main()` only wraps the three smoke-check calls
  (`smoke_check_version`, `smoke_check_bundle_asset`, `get_connected_session_ids`) in a
  try/except that triggers rollback on `SmokeCheckFailed`. But `DeployAborted` — raised by the
  frontend asset upload's size-verification failure, a missing `index.html`, or an `index.html`
  size mismatch — can happen AFTER the backend has already been swapped live (`SwapBackend`
  runs earlier in the same sequence, unconditionally before the frontend section). When that
  happens, the script exits via the top-level `except DeployAborted` handler with zero smoke
  checks and zero rollback, leaving an unverified backend swap live — directly contradicting the
  exception class's own docstring: `"""A pre-upload gate failed. Nothing on the server has been
  touched."""` (true when raised during the BUILD phase, false once execution has passed the
  backend swap).

## Implications for Jengo

When reviewing (or writing) ANY deploy/rollback hardening PR:
1. Find the exclusion list's definition site, then check EVERY function that touches the live
   directory (not just the one whose name suggests it's the relevant one) for whether it
   actually applies the list — swap, backup, AND rollback are three separate call sites that
   can each independently forget it.
2. Trace every exception TYPE the script can raise mid-deploy (not just the one named in the
   rollback try/except) and confirm which ones are actually caught by the rollback path versus
   which escape to a bare top-level handler. A partial multi-step deploy (one component swapped,
   the next still uploading) is exactly the state a rollback gate is supposed to protect —
   verify the try/except's scope actually covers the window after the FIRST live-touching step,
   not just after the LAST one.
3. Don't accept a docstring's safety claim ("nothing has been touched") as still true later in
   the same function — re-verify it holds at the specific point where the exception is actually
   raised, not just at the point the class was designed for.

## Connections to Existing Knowledge

- Same review discipline as `knowledge/review-dod-claims-existing-route-guard-but-none-exists-869eckp84.md`
  (a Definition-of-Done / docstring assertion about existing protection is a claim to verify, not
  inherit) — here the claim is inside the code itself (`DeployAborted`'s docstring), not a DoD bullet.
- Same shape as `knowledge/review-capability-removal-safety-claim-restale-on-concurrent-merge-869ecnnyg.md`
  (a safety argument can be true at the point it was written and false at the point it's actually
  exercised) — here the "point" is a specific line number inside one function, not a concurrent
  merge.
- Zero-Tolerance Rule 13 ("Deploys never overwrite live data + verified backups... verify backups
  by content, not existence") is the constitutional version of finding #1 here — this is the
  first concrete instance of that rule being violated by a NEW rollback feature meant to enforce
  it.

## Actionable Takeaways

- Added as the 21st numbered "run BEFORE forming verdict" branch in
  `jengo-agi/Services/AgentCoordinator.cs`'s `BuildReviewTaskPrompt` (ROLLBACK-ASYMMETRIC-EXCLUSION-LIST
  CHECK), so future review-mode sessions check this automatically on any deploy/rollback PR.
- When Jengo itself writes a deploy script with an exclusion list, define ONE filtered helper
  function all three paths (swap/backup/rollback) call, rather than three independent
  implementations that can drift.
