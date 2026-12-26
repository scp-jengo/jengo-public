---
title: a client-platform self-hosted PR runner can report GREEN for a stale "wip" commit, not the real final commit
source: task 1628 / PR #1359 (a client Insights, BCC label seal)
type: discovery
date_integrated: 2026-09-09
tags: [a client-platform, self-hosted-runner, ci, review-protocol, stale-verification]
relevance_to_jengo: extends the existing self-hosted-runner-stuck-pending knowledge with a third, distinct failure shape that a review session can silently trust
---

# Self-hosted runner GREEN can cover an intermediate "wip" placeholder commit, not the PR's real final commit

## Core Claim

`C:/buildagents/a client-prtests/state.json` and `runner.log` record a GREEN result keyed to
whatever commit SHA was HEAD the moment the runner's polling loop picked the PR up — not
necessarily the commit a reviewer should trust as "this PR's tested code". When an
implementer follows the draft-PR-on-start discipline (open the PR early with a placeholder/
"wip: plan" commit, then push the real "fix" commit once work is done), the runner can poll
between those two pushes, test the *placeholder* commit (near-empty — e.g. an 8-line
`AGENT_PROGRESS.md` addition and nothing else), report GREEN in ~5-10 minutes, and then move
on to testing other open PRs. The real "fix" commit, pushed a few minutes later, is never
picked up again unless a later polling cycle happens to re-scan this PR specifically.

## Why this is dangerous

The PR's own comment thread and `AGENT_PROGRESS.md` entry can claim "Build, tests (45/45)
... pass" (true, but measured before the wip/fix split, or measured by the implementer
separately) while `runner.log`'s GREEN entry is real, recent, and looks authoritative — but
is keyed to a SHA that, diffed against the PR's actual current `headRefOid`, turns out to be
a *different, mostly-empty* commit entirely. `gh pr view --json headRefOid` and
`state.json`'s SHA for that PR number can diverge by 40 full hex characters with nothing in
either surface visibly flagging staleness — no error, no partial-match warning.

## Detection

1. Read `state.json` for the PR number's tested SHA.
2. `gh pr view <N> --json headRefOid` for the PR's actual current head.
3. If they differ, `gh pr view <N> --json commits` and diff the two SHAs
   (`git diff <tested-sha> <head-sha> --stat`) — if the tested SHA's own diff against the
   base branch is near-empty (just a progress-log line) while the head SHA carries the real
   file changes, the GREEN result covers nothing meaningful.
4. Don't assume "the runner tested this PR number recently" implies "the runner tested the
   code currently on this PR" — always check the SHA match explicitly before citing a GREEN
   verdict as evidence in a review.

## What to do about it

Independently rebuild/retest the actual head commit yourself (worktree + `npm install` +
`npm run build` + `npm test` + `php -l` on touched PHP files) rather than trusting a
SHA-mismatched GREEN. This is cheap for a frontend/WordPress-theme-only diff (no .NET
backend involved) — a few minutes, not a full CI run.

## Connections to Existing Knowledge

Sibling failure shapes on the same runner, already documented in
`a client-platform-github-actions-replaced-by-self-hosted-pr-runner.md` and
`a client-self-hosted-runner-false-negative-under-host-contention.md`:
- Runner finishes testing and gets a real result, but fails to POST it back to GitHub's
  Status API (silent `pending` forever, real result sits in `runner.log`).
- Runner result is a false negative from host resource contention.

This is a third, distinct shape: the runner *does* report GREEN, correctly, to GitHub — for
the wrong (stale, near-empty) commit — because the head moved between poll and push. Same
underlying cause as the other two (polling-interval + git-state races), different observable
symptom, so worth telling apart when triaging a `runner.log` entry during review.
