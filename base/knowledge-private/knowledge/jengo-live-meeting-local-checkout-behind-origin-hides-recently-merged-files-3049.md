---
title: jengo-live-meeting's local dev checkout can be many commits behind origin/master — a file grep can wrongly conclude code doesn't exist
source: task 3049 (JengoWork board 6), 2026-09-09, refinement session
type: pattern
date_integrated: 2026-09-09
tags: [jengo-live-meeting, refinement-investigation, stale-checkout, git-drift]
relevance_to_jengo: same family as the already-documented "deployed instance data dir differs from dev checkout" gap, but one layer earlier — here the LOCAL dev checkout itself lagged origin/master, not just deployed-vs-dev.
---

# jengo-live-meeting: `<jengo-root>-live-meeting`'s checked-out `master` can sit many commits behind `origin/master`, so a routine `ls`/`find` for a file the task names can come back empty even though the file is real and merged

## Core claim

While refining task 3049 (per-item board-routing classification), `lib/board-routing.js` and
`test/board-routing.test.js` — both named explicitly in the task's own description — did not
exist anywhere in the local checkout (`find` over the whole repo came back empty). `git status`
showed `Your branch is behind 'origin/master' by 8 commits, and can be fast-forwarded` — the
local branch simply hadn't pulled the PR (#11, task 866) that added those files. `git show
origin/master:lib/board-routing.js` immediately produced the real, correct file.

## Why this is easy to misread

A missing file during refinement investigation invites two wrong conclusions: (a) the task's
own file-path citation is wrong/stale, or (b) the described feature doesn't exist yet and the
task needs an "implement from scratch" spec instead of a "fix existing behavior" spec. Both are
wrong here — the code exists, cleanly, on `origin/master`; only the local sandbox clone hadn't
caught up. Trusting the empty `find` result would have produced a spec written against a
guessed reimplementation instead of the real, already-shipped abstraction (`classifyMeetingBoard`,
`resolveTargetBoard`, `store.targetBoard`, `handleDraftDecision`'s existing per-item override
mechanism) — a materially worse spec even though it would have looked plausible.

## Actionable takeaway

Before concluding a file a task cites doesn't exist in a local checkout, run `git status` (or
`git log <branch>..origin/<branch> --oneline`) first. If the local branch is behind, read the
target file via `git show origin/<branch>:<path>` (or `git fetch` + checkout) rather than
trusting the working tree. This is now folded into refinement Phase 2 code-investigation habit
for any repo, not just jengo-live-meeting — but jengo-live-meeting specifically already had a
known deployed-vs-dev-checkout gap (see the sibling knowledge doc below), so a session working
this repo should check BOTH: is the local checkout behind origin, AND is the deployed instance
running something different again from origin/master.

## Connections to existing knowledge

- Sibling of
  [[jengo-live-meeting-per-meeting-board-classification-misfiles-mixed-topic-action-items-3036]]
  — that note covers the deployed-instance-vs-dev-checkout gap; this one covers a second,
  earlier gap (local-checkout-vs-origin) in the same repo's investigation chain.
