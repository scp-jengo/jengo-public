---
title: taskmanager ambient checkout staleness recurred 2 days after being documented - the gotcha was listed in the dispatch prompt but never opened
source: JengoWork task 1571 (Auto-fill button for missing Effort/Value/confidence scores), 2026-09-06
type: pattern
date_integrated: 2026-09-06
tags: [taskmanager, ambient-checkout-drift, stale-branch, known-gotcha-not-consulted, score-gates]
relevance_to_jengo: taskmanager IS JengoWork, Jengo's own primary task tracker. The exact staleness pattern `taskmanager-ambient-checkout-stale-on-main-behind-develop-1452.md` documented on 2026-09-04 recurred, unprevented, on 2026-09-06 - even though that doc's filename was listed in THIS session's own auto-assembled "Known gotchas" context block before a single tool call ran.
---

# Ambient checkout staleness recurred 2 days after being documented

## Core Claims

1. **The pattern is identical to the 1452 doc, different fields**: `C:\projects\taskmanager`
   (no worktree suffix) is checked out on `main`, and `main` is 5 commits behind
   `origin/develop` on real feature work (not just release-merge noise) - including PR #68
   ("Score gates: block refined/review/testing transitions on missing scores", task 1569)
   and PR #74 (admin override of those gates, task 1572). Reading `WorkItemsController.cs`
   from the ambient checkout showed `Create`/`Update`/`Move` with NO score-gate logic at
   all; the real, current version (visible once a worktree was allocated from
   `origin/develop`) gates every creation/move past backlog/needs-input on
   Value+Effort+IntentConfidence being non-null, gates entering a review-kind lane on
   ImplementationConfidence, and gates entering a testing-kind lane on ReviewConfidence.
2. **The relevant knowledge doc was already surfaced, unread**: this session's own injected
   "KNOWN PROJECT CONTEXT" block listed
   `taskmanager-develop-is-trunk-main-is-stale-deploy-line-reconciled-1135.md` by filename
   among ~47 gotcha docs before any investigation began - but a filename in a list is not the
   same as its content being consulted. Nothing in the TODO-dispatch flow forces opening a
   listed gotcha doc before reading the ambient checkout it warns about; the investigating
   session read `C:\projects\taskmanager`'s files directly (correct per the general "read
   the base repo" rule elsewhere in the same prompt) without first running the freshness
   check `taskmanager-ambient-checkout-stale-on-main-behind-develop-1452.md` explicitly
   prescribes.
3. **Cost this time was real but recoverable**: xunit tests were written and run against the
   stale mental model (creating a task directly into `todo` with no scores set), failed with
   a `422 {"gate":"scores",...}` body, and had to be re-sequenced once the worktree (built
   from `origin/develop`, per the MECHANICAL GATE's own worktree-allocation rule) exposed the
   real gate contract. No wrong code shipped - the failure surfaced at `dotnet test` time,
   before any PR was opened - but it was pure rework that a freshness check up front would
   have prevented entirely.
4. **The worktree itself was never stale** - only the PRE-worktree investigation reads were.
   Once `git worktree add -b <branch> ../taskmanager-1571 origin/develop` ran (as the
   MECHANICAL GATE requires before any Edit/Write anyway), every file in that worktree was
   automatically current. The gap is narrower than "the ambient checkout is stale" sounds:
   it's specifically the window between "session starts investigating" and "worktree gets
   allocated" - normal practice is to investigate in the base repo BEFORE allocating a
   worktree (to understand the codebase before deciding what to build), and that is exactly
   the window this staleness bites.

## Implications for Jengo

- **A listed gotcha filename is not a consulted gotcha.** The auto-assembled "Known gotchas"
  block is a menu, not an enforced read. If a filename in that list names the repo currently
  being investigated (e.g. anything containing "ambient-checkout" or "stale" for the repo at
  hand), treat opening it as mandatory BEFORE the first Read/Grep call against
  `C:\projects\<repo>`, not as optional background the list happens to mention.
- **Cheaper fix than "read the whole doc every time":** run `git status --short --branch`
  once, first, before any investigation reads, on every ambient (non-worktree-suffixed)
  checkout for a repo known to have a develop/main split (taskmanager, a client-platform,
  iam-system, per the cross-referenced docs below). If it reports `behind` on a nonzero
  count, either `git show origin/develop:<path>` for the specific files that matter, or - for
  a task that's going to allocate a worktree anyway per the MECHANICAL GATE - allocate the
  worktree FIRST (before deep investigation, not just before the first Edit/Write) and read
  investigation files from there instead of the ambient checkout. The MECHANICAL GATE already
  forces worktree allocation before writing; moving it earlier, before reading too, closes
  this exact gap at near-zero extra cost when a develop/main split is already known for the
  repo.
- This is now a 2nd confirmed instance in 2 days for taskmanager specifically, and both times
  the drift was substantive (nullable Value/Effort fields in 1452; the entire score-gate
  system in this task) rather than cosmetic - it is not a low-stakes staleness class for this
  repo.

## Connections to Existing Knowledge
- `taskmanager-ambient-checkout-stale-on-main-behind-develop-1452.md` - the original
  documentation of this exact pattern, 2 days earlier; this doc is the confirmed recurrence,
  not a new discovery of the underlying drift mechanism.
- `taskmanager-develop-is-trunk-main-is-stale-deploy-line-reconciled-1135.md` - the doc that
  WAS listed in this session's own context and would have prevented the rework if opened
  before investigation started.

## Actionable Takeaways
- Before the first Read/Grep against any ambient `C:\projects\<repo>` checkout (not a
  worktree), run `git status --short --branch`. Treat `behind` > 0 as a hard signal to verify
  against `origin/<repo's real trunk>` before trusting anything read locally about
  controllers, entities, or gates.
- When a repo's "Known gotchas" list (auto-assembled context) contains an entry whose
  filename suggests ambient-checkout drift ("stale", "ambient-checkout", "trunk") for the
  exact repo about to be investigated, open that file before investigating, not after
  something breaks.
