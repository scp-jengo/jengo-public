---
title: A review worktree's LOCAL develop branch ref can be stale even when origin/develop is current — manual git diff against the bare branch name gives a false scope-creep signal
source: JengoWork task 1886 (jengo-web board 46), review dispatch, 2026-09-09
type: pattern
date_integrated: 2026-09-09
tags: [git, review, worktree, scope-check, compiled-dist-twin, false-positive, jengo-web]
relevance_to_jengo: applies to every review session that runs a manual `git diff <base>...<head>` (not `gh api compare`) against a pre-existing worktree left behind by a prior implementation session
---

# Local `develop` ref staleness produces a false scope-creep/compiled-twin-drift signal

## Core Claim

`gh api repos/<owner>/<repo>/compare/<base>...<head>` always resolves `<base>` against
the GitHub-hosted branch (equivalent to `origin/<base>`) — it is authoritative. A
worktree's own LOCAL branch ref of the same name (`develop`, tracked but not
`origin/develop`) can be arbitrarily far behind if the worktree was created earlier in
the day and nothing has run `git fetch` since. Any manual follow-up `git diff
develop...HEAD -- <path>` (bare branch name, not `origin/develop`) silently uses the
STALE local ref, and can report a real-looking diff for a file the PR never touched —
directly contradicting the `gh api compare` result and the PR's own `--json files` list.

## Key Concepts

- **Local branch ref vs. remote-tracking ref**: `git branch develop` (or an earlier
  `git checkout develop`) creates a LOCAL ref that only advances on an explicit
  `git pull`/`git fetch && git merge` — it does not auto-track `origin/develop`'s tip.
  `origin/develop` (the remote-tracking ref) DOES advance on any `git fetch`, and is
  what `gh api .../compare` and `gh pr view --json mergeable` are computed against.
- A pre-existing task-named worktree (`C:/projects/<repo>-<taskId>`, left behind by an
  implementation session hours or days earlier) is exactly where this bites: the
  worktree's local `develop` ref is frozen at whatever it was when the worktree was
  first created or last fetched, while `origin/develop` has since moved.

## Evidence (task 1886, jengo-web PR #22)

`gh api repos/<github-org>/jengo-web/compare/develop...15d904e...` reported `ahead_by: 2,
behind_by: 0` — correct, and matched the PR's own `--json files` list (8 files, no
`backend/src/server.ts`). Independently running `git -C
/c/projects/jengo-web-1886 diff develop...HEAD -- backend/src/server.ts` (bare
`develop`, no `git fetch` run first) showed a real +14 line diff — apparently
contradicting the file list, and looking exactly like the COMPILED-TWIN
FALSE-POSITIVE pattern (a `dist/server.js` diff existed in the PR with no matching
`src/server.ts` change). Checking `git rev-parse develop origin/develop` showed they
pointed at different commits (`149189a` vs `b0e9e77`) — local `develop` was several
commits behind. After `git fetch origin develop`, `git diff origin/develop...HEAD --
backend/src/server.ts` correctly showed zero diff, matching the PR's file list. The
`dist/server.js` diff in the PR was confirmed to be exactly what the
COMPILED-TWIN-FALSE-POSITIVE check predicts: a stale-on-develop compiled twin that this
PR's own build step (`npm run build`, run as part of verification) happened to
resync — not scope creep.

## Implications for Jengo

- Whenever a manual `git diff <base>...<head>` is used as a SECOND-OPINION check on top
  of `gh api compare` (e.g. to verify the COMPILED-TWIN-FALSE-POSITIVE check, or to
  read what a sibling PR actually changed for the STACKED-PR-ON-MERGED-PREDECESSOR
  check), always use `origin/<base>`, never the bare local branch name — and run
  `git fetch origin <base>` first if there's any doubt the worktree is fresh.
- A discrepancy between `gh api compare`'s file list and a local `git diff` is itself a
  signal to check `git rev-parse <base> origin/<base>` for a mismatch before concluding
  the PR has undisclosed scope — the local ref being stale is a far more common
  explanation than the PR's own `--json files` output being wrong.

## Connections to Existing Knowledge

- [[review-compiled-dist-twin-drift-false-scope-creep]] — the underlying compiled-twin
  pattern this stale ref nearly caused a false alarm about.
- [[jengo-web-committed-dist-autocrlf-noise-vs-real-diff]] — a sibling jengo-web-specific
  false-positive-diff pattern (line-ending noise), different root cause, same repo.

## Actionable Takeaway

Before trusting ANY manual `git diff`/`git log` command against a base branch inside a
worktree that could be more than a few minutes old, run `git fetch origin <base>` and
use `origin/<base>` explicitly, not the bare branch name.
