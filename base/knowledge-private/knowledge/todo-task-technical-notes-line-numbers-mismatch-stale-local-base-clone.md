---
title: Task technical notes citing line numbers that don't match the local file — check base clone staleness before doubting the notes
source: Task 869ecwc0e (seo-god), 2026-08-03
type: pattern
date_integrated: 2026-08-03
tags: [git, stale-clone, base-repo, seo-god, false-negative, phase-1-verification]
relevance_to_jengo: extends the known base-repo-staleness problem family (a client-platform divergence,
  seo-god hollow-clone-on-first-access) with a new, cheap detection signal — a task's own technical
  notes citing exact code/line numbers is itself a freshness oracle for the local clone, independent
  of any git fetch/log inspection.
---

# Stale local base clone masquerading as "feature doesn't exist" during TODO diagnosis

## Core Claims

1. A ClickUp task's "Technical notes" section quoting exact line numbers (`~regel 716-760`,
   `~regel 860+`) is not just documentation for a human reviewer — it is a strong, checkable claim
   about the state of the file *at the moment the task was written*. If a fresh `grep`/`wc -l` on the
   local base clone doesn't match (file is shorter, cited identifiers don't exist anywhere in the
   file), that is evidence the LOCAL CLONE is stale, not that the task's notes are wrong or describe
   a not-yet-built feature.
2. On task 869ecwc0e, the task described `isDefaultTab`-gated language tabs in
   `frontend/src/pages/URLFAQPage.tsx` at seo-god. The local clone at `C:/projects/seo-god` had zero
   matches for `isDefaultTab` or any language-related identifier anywhere in `frontend/src/`, and the
   file was 712 lines against the task's cited ~860+. This looked exactly like "the feature was never
   implemented, or the notes describe a different/future file."
3. `git fetch origin develop` + `git log --oneline origin/develop -5` immediately falsified that: the
   local clone was 20 commits (`991edc8..1590586`) behind `origin/develop`, including exactly the PR
   (#619, `4d142930`) that added the language-tab feature the task's technical notes describe.
   `git pull --ff-only` brought the file to 995 lines with `isDefaultTab` at line 84 and the exact
   `~716`/`~860` line numbers the task cited.
4. This is a DIFFERENT failure mode than the two other seo-god base-clone issues already in the
   auto-memory index: `seo-god-repo-access-and-hollow-base-clone.md` (clone was completely empty —
   trivially detected by an empty directory listing) and general repo-divergence patterns on
   a client-platform (diverged in BOTH directions — ahead and behind). A clone that is *cleanly behind
   by N commits with zero local divergence* gives no obvious symptom on its own; `git log`/`grep`
   inside it looks completely normal, just outdated. The only tell is an external ground truth — here,
   the task's own cited line numbers — contradicting what the clone shows.

## Key Concepts

- **Freshness oracle**: any piece of task metadata that makes a falsifiable claim about exact code
  state (line numbers, quoted snippets, named functions/components) doubles as a cheap staleness
  check for whatever local clone is about to be used to investigate it — before spending effort
  concluding the feature is missing/the notes are wrong.
- **Clean staleness** vs. **divergence**: "behind by N, ahead by 0" (this case) is silent and
  low-drama — `git status` even reports "can be fast-forwarded", not "diverged". It is easy to skip
  the fetch/pull step entirely because nothing *looks* broken; the file just reads like an earlier,
  simpler version of itself.

## Architecture / Mechanism

Sequence that caught it (Phase 1 of the TODO-task flow, before writing any code):
1. `grep -n "isDefaultTab" frontend/src/pages/URLFAQPage.tsx` → zero matches; `wc -l` → 712 lines
   (task cited line 716+).
2. Broadened the search repo-wide (`grep -rln "isDefaultTab" frontend/src/`) → still zero. This ruled
   out "wrong file" as the explanation, since the pattern doesn't exist ANYWHERE in the tree.
3. `git log --all --oneline -i --grep "faq"` on the same clone DID surface the commit that added the
   feature (`4d142930 feat: FAQ's per taal bewerken in het dashboard + push bewaart handwerk (#619)`)
   — so the commit existed in the repo's object database, just not reachable from the checked-out
   `develop` ref.
4. `git branch -a --contains 4d14293` showed `remotes/origin/develop` DID contain it, while
   `git merge-base --is-ancestor 4d14293 HEAD` on the local `develop` said NOT ANCESTOR — the direct
   confirmation that local `develop` and `origin/develop` had split.
5. `git status` (not yet fetched) reported "behind 'origin/develop' by 20 commits, can be
   fast-forwarded" — the cheapest possible check, and the one that should have run FIRST, before any
   of steps 1-4's investigation.

## Implications for Jengo

- **Before treating a Phase-1 "grep for feature X in the local base clone → not found" result as
  conclusive, run `git fetch origin <branch> && git status` first if the clone hasn't been touched
  recently in this session.** This is cheaper than the multi-step commit-archaeology sequence above
  and would have caught this instantly.
- **A task's own technical notes citing specific line numbers are worth treating as a checkable
  assertion, not just prose.** A mismatch is a strong, specific signal to check clone freshness
  before concluding the notes are stale/wrong or the described code doesn't exist — much stronger
  than a vague "this doesn't look right" feeling.
- Generalizes past seo-god: any repo where the orchestrator's TODO dispatch reuses a long-lived local
  base clone (not a fresh-per-task worktree) is subject to this exact "clean staleness" mode,
  independent of whether that repo has a known history of divergence. Don't assume a repo is safe
  from this just because it isn't on the known-diverged list (a client-platform) — seo-god had no
  prior divergence history and still drifted 20 commits behind between sessions.

## Connections to Existing Knowledge

- `seo-god-repo-access-and-hollow-base-clone.md` (auto-memory) — same repo, different staleness
  shape (empty vs. cleanly-behind).
- `review-time-stale-baseline-diverged-repo-false-regression-check.md` — same root problem
  (long-lived local base clone used as ground truth without a fresh fetch) at a different call site
  (review-time regression baseline vs. this doc's TODO-time feature-existence check).
- `a client-platform-base-repo-develop-diverged.md` (auto-memory) — the standing bidirectional-
  divergence case; this doc's case is the simpler unidirectional (behind-only) variant.
- `jengo-system-private/protocols/ROBUST_TASK_CONFIG_DATA_ACCESS.md` — Phase 1 data-access
  discipline; addendum §5 added alongside this doc to generalize the "fetch before trusting a local
  grep-miss" rule from config/backlog files to source code investigation.

## Actionable Takeaways

- At the start of any TODO-task code investigation, if the base clone hasn't been fetched this
  session, run `git fetch origin <default-branch>` and check `git status`/`git log HEAD..origin/<branch>`
  before grepping for expected code. If behind, `git pull --ff-only` before concluding anything about
  what the code does or doesn't contain.
- Treat a task's cited line numbers/snippets as a freshness check: if they don't match, first ask
  "is my clone behind?" before "did the notes reference the wrong file/a not-yet-built feature?".
