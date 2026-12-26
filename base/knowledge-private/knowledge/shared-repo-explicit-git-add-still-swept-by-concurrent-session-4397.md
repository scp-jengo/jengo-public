---
title: Explicit-path `git add` does not protect a shared-clone commit from a concurrent session's staged content
source: JengoWork task 4397, JengoKnowledge (<github-org>/jengo-knowledge) review session
type: pattern
date_integrated: 2026-09-29
tags: [git, shared-repo, concurrency, jengo-knowledge-private, session-wrapup]
relevance_to_jengo: every session's mandatory wrap-up step commits to jengo-knowledge-private, a shared (non-worktree-isolated) clone multiple concurrent sessions write into
---

# Core Claim

The existing "NEVER `git add -A`" guidance (CLAUDE.md Steps B/C/E, and the earlier
task 869efqfd4 incident) assumes the risk is *untracked* files riding along. It is not enough
on its own: even `git add <exact-path-1> <exact-path-2> ...` followed by `git commit` can still
sweep in a **concurrent session's own staged-but-not-yet-committed edit to a file you didn't
touch**, because `git commit` (with no `--` pathspec of its own) commits the *entire index* at
the moment it runs, not just whatever your own `git add` call staged. In a shared clone with no
per-session index isolation, another session's `git add` on its own file can land in the shared
index between your `git add` and your `git commit`.

Confirmed 2026-09-29: reviewing task 4397 (jengo-knowledge), the wrap-up commit was staged with
`git add logs/reflection.log.md logs/session-counter.txt events/session.jsonl events/reviewer.jsonl`
— four explicit paths, no `-A`. `git commit` nonetheless produced a 5-file commit; the fifth,
`knowledge/jengo-cloud-workspace-stale-manual-deploy-outage-4471.md`, was a legitimate 6-line
addendum a *different*, concurrently-running reviewer session (working task 4471) had already
`git add`ed for its own commit. The content itself was correct and not lost — it just landed
under this session's commit message/attribution instead of the other session's, since that
other session's own subsequent `git add`+`git commit` for the same file found nothing left to
stage.

# Implications for Jengo

This is a labeling/attribution artifact, not data loss — do not try to "fix" it by rewriting
history (amend/reset) once already pushed; that risks actually destroying a concurrent session's
real commit in flight, which is strictly worse than a misattributed message. The correct
mitigation is preventive: **run `git status --short` (or `git diff --cached --stat`) immediately
before the `git commit` call in any shared (non-worktree-isolated) repo** — `jengo-knowledge-private`,
`jengo-identity-private`, `jengo-system-private`, `jengo-world-private`/`jengo-world-owner`,
`jengo-registry-machine` — and confirm the staged file list matches exactly what you intended to
add, even when every `git add` call you made used explicit paths. If an unexpected file appears
staged, it is very likely another concurrent session's own in-flight work; leave it staged (don't
unstage/discard it — that WOULD be data loss) and simply proceed, treating the misattribution as
harmless. Do not chase root-causing which other session it belongs to before committing — that
costs time for zero benefit once you've confirmed the content isn't yours to review.

# Connections to Existing Knowledge

- Sibling of `jengo-identity-repos-shared-across-concurrent-sessions.md` and the `git add -A`
  guidance already baked into the orchestration prompt's Steps B/C/E — this doc narrows the
  same underlying risk (shared, non-worktree-isolated clone) to the specific mechanism (`git
  commit` always commits the full index) that survives even when the letter of the "no `-A`"
  rule is followed.
