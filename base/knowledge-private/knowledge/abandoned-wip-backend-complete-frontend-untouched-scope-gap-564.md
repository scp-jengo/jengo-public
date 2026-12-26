---
title: An abandoned WIP with green backend tests can still be missing an entire scope category (frontend) with zero test signal to reveal it
source: task 564 (SEO God, 2026-08-21)
type: pattern
date_integrated: 2026-08-21
tags: [worktree, abandoned-wip, scope-verification, frontend, orchestration]
relevance_to_jengo: a clean build + green tests on an adopted WIP proves the tested slice is correct, it says nothing about whether an entire untested scope category was silently skipped
---

# Abandoned WIP backend-complete/frontend-untouched scope gap (task 564)

## Core Claims

1. An abandoned WIP worktree (no commits, no PR, no `AGENT_PROGRESS.md` entry — the prior
   session died before reaching even that checkpoint) can be genuinely excellent on the
   slice it covers — clean build, 31/31 new tests passing, real edge-case coverage (OAuth
   token revoked mid-run, retry-without-redoing-earlier-steps) — while silently omitting an
   entire scope category the task explicitly asked for, with **no build or test signal to
   reveal the gap**, because nothing failing tests for code that was never written.
2. The task's own "Scope" section named four deliverable groups: an OAuth controller,
   three pipeline services, a controller+DB pipeline, and **"Frontend: connect-YouTube
   settings, per-article 'Generate video' action + status, bulk toggle."** The abandoned WIP
   fully shipped the first three groups (18 new/modified backend files, 31 tests) and
   touched exactly one frontend file — a token-cost label string, not any of the three named
   UI deliverables.
3. `git status --short`'s file list is not itself proof of completeness against the task —
   it proves file-level activity happened, not that every scope bullet has a corresponding
   file. The check that actually catches this gap is re-reading the task's own scope/AC list
   line-by-line and asking "which file(s) implement this specific bullet?" for each one,
   not "does everything that exists here look good?".
4. A related, narrower finding in the same WIP: a test file named
   `ZZManualSmokeTestDoNotCommit.cs` existed alongside the real unit tests — a real xUnit
   `[Fact]` that calls live OpenAI TTS/image endpoints using an env-var API key, meant for
   the prior session's own local manual verification, self-documented by its own filename as
   not-for-shipping. It built and (if an API key were present) would have run cleanly as
   part of `dotnet test` — nothing about the build/test gate would have caught it if left in.

## Mechanism

Backend-only test suites can only fail on backend-only regressions. A WIP that never touched
`frontend/` produces a test run that is 100% green for exactly the same reason a WIP that
never touched a specific backend file would be green on that file's absence — the tests
that would exercise the missing piece simply don't exist yet, because the missing piece
doesn't exist yet. "31/31 pass" answers "is what's here correct", never "is everything
that was asked for here at all".

The fix is procedural, not technical: treat the task description's own Scope/AC list as the
completeness checklist, walked bullet-by-bullet against the adopted WIP's file list, BEFORE
trusting a green build+test run as evidence the WIP is ready to ship. A green suite is
necessary evidence for the part that exists; it is not sufficient evidence that the whole
scope exists.

## Worked Example (task 564, SEO God)

`git worktree add`'s pre-existing worktree `seo-god-564` (branch
`feature/564-video-youtube-generation`) had, per `git status --short`:
- 14 new + 14 modified backend files: `YouTubeOAuthController`, `VideoGenerationController`,
  `IVideoScriptService`/`IVideoRenderProvider`/`IYouTubeUploadService` +
  implementations, `VideoGeneration` EF model + migration, `WordPressSyncService` embed
  injection at all 4 sync call sites, `BulkController` bulk action, token-cost config —
  and 31 passing new tests covering exactly the edge cases the task named by name.
- Exactly ONE modified frontend file: `TokenHistoryPage.tsx`, adding one label string to a
  cost-history dropdown. Zero new frontend files. No YouTube-connect UI, no per-article
  status/retry panel, no bulk-action menu entry — despite the task's Scope section naming
  all three explicitly and its Acceptance Criteria requiring "User can connect a YouTube
  channel via OAuth and see connection status" (a UI claim, not a backend-only one).

Cross-checking backend build+test health alone would have concluded "WIP is essentially
done, ship it" — dotnet build was clean and 31/31 (later 649/650, one pre-existing unrelated
flake) passed both before and after. Only re-reading the task's own four-bullet Scope list
and asking "where's the frontend bullet's file?" surfaced that ~40% of the named scope
(by deliverable count, not line count — the backend was the harder, larger piece) was
entirely unstarted. The session then built the three missing frontend pieces itself
(YouTube connect/disconnect row on Distribution Channels mirroring the existing X/LinkedIn
row pattern, a new `VideoGenerationPanel` component with per-step retry mounted on the
article editor, a bulk "Generate video" menu action) before shipping.

Separately, `ZZManualSmokeTestDoNotCommit.cs` was caught only by eyeballing the full
`git status` file list and noticing a filename that didn't match the naming convention of
its siblings (`VideoScriptServiceTests.cs` etc.) — not by any build or test failure. It was
deleted before commit.

## Implications for Jengo

- When adopting an abandoned WIP worktree (protocol 4b/4c in the TODO-task prompt), after
  confirming staleness (not a live concurrent session) and before trusting a clean
  build+test run as "ready to ship": re-read the task's own Scope/Acceptance-Criteria list
  and map each bullet to a specific file in the WIP's diff. A bullet with no matching file
  is a real gap regardless of how green everything else is.
- This check costs one read of the task description plus a `git status --short` scan — cheap
  relative to the cost of shipping a PR that silently fails 2-3 of a task's stated
  acceptance criteria and bounces back from review.
- Also scan the full untracked-file list for any filename that breaks the established naming
  convention of its siblings (a `ZZ*`/`*Scratch*`/`*DoNotCommit*`/`*Manual*` prefix/suffix is
  a strong tell) — these are scratch files a prior session used for its own local
  verification and are never meant to ship; delete them before commit, don't just leave them
  because they happen to build.

## Connections to Existing Knowledge

- [[worktree-pending-diff-prior-session]] — the parent pattern: how to detect and evaluate
  an abandoned WIP worktree in general
- [[agent-progress-tense-signals-abandoned-wip-completeness]] — a complementary signal when
  `AGENT_PROGRESS.md` DOES have an entry; this task's WIP had none at all (died before that
  checkpoint), so the scope-bullet cross-check below was the only available completeness
  signal
- [[live-concurrent-worktree-detection-via-repeated-diff-growth]] — must still run first, to
  rule out a live concurrent session, before treating any WIP as adoptable
- [[wip-docblock-claims-unbuilt-sibling-file-plus-unstyled-css-class-869etvabj]] — a second
  confirmed instance of this same shape (a client Insights, 2026-09-03), with two additional
  specific sub-checks: grep for a sibling file the WIP's own comments claim already exists,
  and grep the stylesheet for any new CSS class the WIP's markup introduces

## Actionable Takeaways

- Add "map every Scope/AC bullet to a specific touched file" as an explicit sub-step of the
  abandoned-WIP-worktree protocol, run AFTER staleness confirmation and BEFORE trusting a
  green build/test run as sufficient evidence to ship.
- Add "scan the untracked-file list for naming-convention outliers (scratch/manual/do-not-
  commit markers) and delete before commit" as a standing check when adopting any WIP.
