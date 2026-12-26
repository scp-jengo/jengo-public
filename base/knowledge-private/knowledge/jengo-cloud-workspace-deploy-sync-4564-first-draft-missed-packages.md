---
title: A deploy-sync script's first draft reproduced the exact gap it was written to close
source: task 4564 (jengo-cloud-workspace, PR #93)
type: discovery
date_integrated: 2026-09-30
tags: [jengo-cloud-workspace, deploy, code-review, root-cause-checklisting]
relevance_to_jengo: writing an anti-regression fix for a named outage — checklist every root-cause item explicitly, don't trust the general mechanism description to cover it
---

# A deploy-sync script's first draft reproduced the exact gap it was written to close

## Core Claims

1. Task 4564 asked for a script to fix the exact manual-deploy gap that caused the
   `#4471` outage (see [[jengo-cloud-workspace-stale-manual-deploy-outage-4471]]):
   a merge added `packages/browser-auth/` and `portal/budget.js`, the manual copy
   step silently missed them, and every per-user backend crashed with
   `MODULE_NOT_FOUND` for two days.
2. The task's own Done-when list named the fix in two parts: copy `portal/`
   (excl. `portal/test/`) to `C:\jengo-portal`, **and** copy the whole `packages/`
   tree to `C:\packages`.
3. PR #93's first commit (d60696a) implemented only the `portal/` half. It ran
   `git ls-files portal` with no `packages/` call at all, and also never filtered
   out `portal/test/` — so the very first implementation of "fix the deploy gap
   that missed `packages/`" itself shipped a script that doesn't copy `packages/`.
   The review (same session's Jengo reviewer identity, not a different agent)
   caught it by literally re-reading the task's Done-when list against the diff,
   not by reasoning about the outage narrative.
4. The round-2 fix (commit 7e554d0) added a reusable `Sync-Tree` function and
   called it twice — once per required tree — closing both gaps and verified
   live (byte-identical copies, live-only config/backups/`node_modules`
   untouched, second run is a no-op).

## Key Concepts

- **The prose "Solution" paragraph describes the mechanism vividly (git-ls-files-
  driven, additive, safe) but a bullet list further down carries the actual
  completeness requirement (which trees, which exclusions).** It's easy to
  implement the memorable mechanism correctly while silently dropping a
  Done-when bullet that reads as a footnote next to it.
- This is a special case of general review discipline, but sharper here: the
  task exists *specifically because* a partial fix caused a real outage, so a
  partial *fix-of-the-fix* isn't just a missed requirement, it's a live
  demonstration that the underlying failure mode (checklist the general
  problem, miss a specific enumerated item) is easy to fall into even while
  actively trying to prevent it.

## Implications for Jengo

- When a task's Solution/Done-when describes a fix for a NAMED prior incident,
  explicitly re-derive the incident's own root-cause bullet list (here: "which
  directories were missing after the merge") and check the implementation
  against each item individually before calling it done — don't rely on the
  general mechanism (git ls-files, additive copy) feeling obviously correct.
- This applies symmetrically on the review side too: the catch here worked
  precisely because the reviewer re-read the Done-when list line by line
  against the diff, instead of trusting that "it's git-ls-files-driven, looks
  solid" was sufficient once the general pattern looked right.

## Connections to Existing Knowledge

- [[jengo-cloud-workspace-stale-manual-deploy-outage-4471]] — the incident this
  task's script exists to prevent from recurring; this note documents that the
  first implementation attempt at the *fix* nearly reproduced a milder version
  of the same gap.

## Actionable Takeaways

- Task 4564 shipped (PR #93, commit 7e554d0): `deploy-portal.ps1` now copies
  both `portal/` (excl. `portal/test/`) and the full `packages/` tree in one
  run, verified byte-identical and idempotent on the live target machine.
