---
title: Doc-link silently dropped by an unrelated later full-file rewrite (not a deliberate revert)
source: JengoWork task 297 (SEO God, board 5), pSEO Velocity Integration Step 17
type: pattern
date_integrated: 2026-08-26
tags: [seo-god, documentation, readme, git-archaeology, qa-loop]
relevance_to_jengo: routine fix pattern for "task was done, QA says it's now missing" tickets
---

# Doc-link silently dropped by an unrelated later full-file rewrite

## Core Claims

1. A merged PR (#486) correctly added a README link to a new runbook doc, as its own DoD required.
2. Two weeks later, an entirely unrelated PR ("Add complete self-explanatory setup docs for local
   dev and production", commit 0aa93da9) rewrote the ENTIRE README.md from scratch — 466 lines
   removed, 211 added — as part of a broader documentation overhaul with no intent to touch the
   runbook link specifically. The rewrite's author never knew the link existed; it just wasn't in
   scope for what they were rewriting, so it vanished as a side effect.
3. This is a distinct failure mode from `merged-pr-feature-silently-reversed-by-later-commit-869eg29f6`
   (a deliberate, targeted reversal that even cites the original task by ID). Here there is no
   commit message anywhere that mentions the runbook, the link, or the original task — the loss is
   pure collateral damage from treating a "living" file as disposable/regeneratable.
4. `git log --oneline -- README.md` immediately surfaces both commits in order; `git show <rewrite
   commit> -- README.md` immediately shows the diff swallowing the link along with 200+ other
   unrelated lines. This takes seconds once you know to look, but nothing about the QA report or
   the original PR pointed there directly — the only signal was "the runbook file exists and is
   correct, but the README doesn't link it," which is equally consistent with "the original PR
   never actually added the link" (it did) or "something removed it" (correct answer, requires
   history archaeology to distinguish).

## Key Concepts

- **Living/aggregator file:** any single file that many unrelated PRs each add one entry to over
  time — a top-level README's doc-links section, a shared enum/registry file, a CHANGELOG, an
  onboarding checklist. These files have no natural "owner" PR; every touch is additive-in-intent
  but the file as a whole is fair game for a later full rewrite.
- **Collateral silent regression:** content lost not because anyone decided to remove it, but
  because a later change treated the whole file as replaceable and the specific addition was
  outside that later change's own mental scope.

## Implications for Jengo

- When a QA/testing-failed comment says "X was supposed to happen (per an old merged PR) but isn't
  true anymore," don't assume the original PR's diff was wrong or incomplete. Run
  `git log --oneline -- <exact file>` across ALL history (not just since the original PR) — if a
  later, unrelated-looking rewrite commit touches the same file, diff it specifically for the
  content in question before concluding anything about the original PR's correctness.
- The fix in this class of bug is almost always small: re-add just the lost piece into the
  file's CURRENT structure (which may look completely different from when it was first added) —
  never revert the whole rewrite, and never assume the rewrite was wrong to happen.
- This is the same root cause class as `PR-ALREADY-MERGED SHORT-CIRCUIT`'s "merge-commit-present
  is not the same as feature-still-live" check in the TODO/watchdog prompts, just via an
  ordinary/accidental rewrite instead of a deliberate reversal — the existing "check for a later
  commit touching the same files" instruction already covers this if applied, it just isn't
  triggered by anything more specific than "the file's content changed" (there's no reversal
  commit message to grep for here).

## Connections to Existing Knowledge

- `merged-pr-feature-silently-reversed-by-later-commit-869eg29f6.md` — sibling pattern, deliberate
  vs. collateral distinction.
- `seo-god-github-cli-all-accounts-revoked-746.md` / memory
  `seo-god-github-cli-tokens-revoked-pr-creation-blocked.md` — same task also hit the still-broken
  gh CLI auth; branch pushed via SSH, routed to `needs input` + `HUMAN_ONLY:` per that memory's
  guidance, citing GitHub's own "create a PR" URL.

## Actionable Takeaways

- Add this as a concrete example under the existing PR-ALREADY-MERGED SHORT-CIRCUIT guidance:
  "later commit touching the same files" doesn't require a reversal-flavored commit message to be
  worth checking — an unrelated full-file rewrite is just as capable of erasing a specific prior
  addition, with zero textual trace pointing back at what was lost.
