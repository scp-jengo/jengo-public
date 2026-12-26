---
title: Abandoned WIP with a self-reported "completed" doc entry, and merge-integration gaps between sibling feature branches
source: task 568 (SEO God, multi-pass content pipeline), PR #684, 2026-08-22
type: pattern
date_integrated: 2026-08-22
tags: [worktree-reuse, abandoned-wip, merge-conflict-resolution, cross-cutting-requirement, seo-god]
relevance_to_jengo: two related pitfalls in the TODO-dispatch flow's "find and finish existing work" path — one about what evidence to trust, one about what a develop merge needs to check beyond textual conflicts.
---

# Abandoned WIP with a self-reported "completed" doc entry, and merge-integration gaps between sibling feature branches

## Core Claims

1. A prior session can commit AND push a fully-implemented, fully-tested feature — including
   an `AGENT_PROGRESS.md` entry that literally says "task X (completed)" with Done/Verified/Left
   sections — and still die before the ClickUp-facing finalization steps (mark PR ready, post
   comment, move status). The self-reported "completed" framing is bait for trusting it without
   re-verification; it is not proof the session actually finished the task's own protocol.
2. When merging `origin/develop` into a long-lived feature branch, textual conflict resolution
   (combine both sides' additive changes) is necessary but not sufficient. A sibling PR that
   merged to develop in the meantime can introduce a new CROSS-CUTTING REQUIREMENT ("every X now
   must also do Y") that silently doesn't apply to a NEW X-producing code path your own branch
   is introducing in parallel — because that path didn't exist yet when the requirement was
   written, and git's conflict resolution has no way to notice a call that's simply absent on
   both sides.

## Key Concepts

- **Self-reported completion ≠ session completion.** This repo's own TODO-dispatch protocol
  requires posting a ClickUp comment + moving status to `review`/`testing` as the terminal step
  of "finishing" a task — an `AGENT_PROGRESS.md` entry claiming "(completed)" is just one
  session's own belief about its state at write time, written by the same kind of process that
  can (and did, elsewhere in this session) get interrupted one step later.
- **Cross-cutting requirement drift during merge.** Task 567 (AI-detection auto-scoring, "every
  newly generated article gets scored") landed on `develop` via its own PR after task 568's
  `ContentPipelineService.SavePostAsync` had already been written. 568's save path is a second,
  independent "produce a finished BlogPost" code path alongside the legacy
  `BlogPostGeneratorService.GeneratePostAsync` — but only the legacy path got wired to
  `AIDetectionService.ScoreAsync` (that's the only path task 567's author saw). Nothing about
  the merge conflict output flagged this: `git merge` only complains about textual overlap, and
  there was none here — `SavePostAsync` simply never called the new service, on either side.

## Architecture / Mechanism

Confirmed sequence on task 568 (seo-god):
1. A prior session found an EARLIER prior session's uncommitted WIP (all 8 pipeline pass
   classes, migration, tests, frontend), verified it was stable across repeated checks, and
   committed+pushed it as two commits — the second one literally titled "docs: AGENT_PROGRESS
   entry for task 568 completion (PR #684)", with full Done/Verified/Left sections claiming
   772+445 backend tests and 87 frontend tests passing.
2. That session then stopped — PR #684 was still in **draft** state, ClickUp task 568 was still
   at `todo`, and the only ClickUp comment was the original "Started: ... (draft)" message from
   the very first session in the chain. No comment, no `review` status, no `gh pr ready`.
3. This session picked it up cold via the standard STRUCTURAL CROSS-CHECK (`git worktree list`
   surfaced `seo-god-568`), found the working tree clean and pushed, and did NOT skip
   verification just because the doc entry claimed it was already done — re-ran the full
   backend (772+445) and frontend (build + 93 vitest) suites independently. They passed, which
   is what made trusting the underlying WORK reasonable — but the doc entry's own "completed"
   framing said nothing true about the TASK's ClickUp-visible state.
4. Separately, `develop` had gained 4 sibling PRs since the branch diverged (554, 556, 562,
   567), producing 4 real merge conflicts (AGENT_PROGRESS append-order, Program.cs DI
   registrations, appsettings.json config blocks, `BlogPostGeneratorService.cs` constructor —
   all additive, safe to combine). Resolving those cleanly was NOT the same as auditing whether
   develop's new code (567's `AIDetectionService`) needed to be wired into 568's own new code
   (`ContentPipelineService`) — that gap only surfaced by reading task 567's own acceptance
   criteria ("every newly generated article") against 568's actual save path, not from anything
   git surfaced.

## Implications for Jengo

- When a matching worktree's diff looks "complete" (clean build, full green test suite, a
  glowing progress-log entry), that is grounds to trust the CODE, not grounds to skip the
  TODO-dispatch flow's own finalization gate (PR ready, comment, status). Finish the protocol
  from wherever it stopped — don't treat a "(completed)" doc-entry title as equivalent to the
  task actually being finalized.
- After resolving a develop-merge's textual conflicts, do one more pass: for each NEW
  service/requirement the sibling PRs introduced (grep `Program.cs`'s new DI registrations, or
  skim the sibling PR titles), ask "does MY branch's own new code produce the same class of
  output that requirement targets, and does it call the new service?" This is a semantic check
  a green build/test suite won't catch on its own if neither side's tests exercised the missing
  call — add a test for the fix, not just the fix itself (done here:
  `ContentPipelineServiceTests` didn't need a new test since the existing full-run test now
  exercises `AIDetectionService` via the real DI-shaped constructor wiring).

## Connections to Existing Knowledge

- Sibling family to [[worktree-pending-diff-prior-session]] and
  [[live-concurrent-worktree-detection-via-repeated-diff-growth]] — but those cover an
  *uncommitted* WIP; this is the next stage, an already-committed-and-pushed WIP whose own
  progress note claims a finish state the ClickUp task contradicts.
- Sibling to [[watchdog-live-implementation-never-posted-to-clickup-869em1mcp]] — that case was
  zero commits, a silent multi-hour death; this case is real commits with a self-reported
  "done," died one step later (finalization, not implementation).
- Distinct from the general "reconcile shared source-of-truth file" merge guidance already in
  the TODO-dispatch prompt (which is about not re-duplicating an array/constant a sibling
  de-duplicated) — this is about a *behavioral* requirement (a service call), not a data
  structure, and it can be invisible to git's conflict view entirely since neither side's text
  overlaps.

## Actionable Takeaways

- Treat an "AGENT_PROGRESS (completed)" entry on a WIP-adoption task as an interrupted
  session's checkpoint, not as authorization to skip re-verification or skip the finalization
  steps.
- After any develop-merge with real conflicts, explicitly ask "did any sibling PR add a
  cross-cutting requirement my own branch's parallel code path should also satisfy?" — check
  it against the sibling task's stated acceptance criteria, not just against what merged
  textually clean.
