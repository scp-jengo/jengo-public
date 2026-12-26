---
title: A verified fix can sit staged-but-uncommitted in a task's own worktree after a sibling session dies mid-flight, with AGENT_PROGRESS.md falsely claiming it already shipped
source: task 869etvaam, PR #1299, a client Insights, 2026-09-02
type: pattern
date_integrated: 2026-09-02
tags: [worktree-pool, review-protocol, concurrent-session-collision, agent-progress-md, a client-platform]
relevance_to_jengo: closes a gap in the REVIEW dispatch's PR-state check — `gh pr view` only sees committed+pushed state, never a worktree's own uncommitted work
---

# Orphaned staged-but-uncommitted fix in a sibling session's worktree

## Core Claims

1. A TODO-dispatch session can independently start implementing the same task a REVIEW
   session is about to look at, discover mid-flight that a PR already exists for it, pivot
   to fixing a real bug it finds in that PR directly on the PR's branch — and then die
   (crash, timeout, orchestrator cutoff) after `git add`/local verification but *before*
   `git commit`/`git push`.
2. That session's own `AGENT_PROGRESS.md` entry can unconditionally claim the fix was
   already pushed ("Pushed directly to #1299's branch") even though the actual git
   operations never ran — the progress note and the git action are not atomic, and nothing
   forces the note to be written only after a successful push.
3. `gh pr view`/`gh pr diff` — the standard REVIEW-dispatch tool for "does this PR still
   have the reported issue" — is blind to this entirely: it only ever sees GitHub's remote
   state, never a local worktree's staged-but-uncommitted content. A review session that
   trusts the PR diff alone will independently re-discover and re-fix the exact same bug,
   wasting a full verification cycle, or — worse — merge the PR without the fix if the bug
   is subtle enough to miss on a second pass.
4. The tell is a worktree matching the task's own ID that is NOT clean (`git status
   --porcelain` shows staged changes) while its HEAD commit matches the PR's current
   `headRefOid` exactly — i.e., the worktree is sitting exactly at the PR's tip with real,
   uncommitted work layered on top.

## Key Concepts

- **Staged-but-uncommitted vs. committed-but-unpushed vs. pushed-but-unmerged**: three
  distinct states of "not yet in the PR," each requiring a different recovery action. This
  pattern is specifically about the first (staged locally, index has it, HEAD doesn't).
- **AGENT_PROGRESS.md as a claim, not a fact**: every existing "verify deferred/claimed work"
  check in the review protocol (DEFERRAL-TARGET, DOD-ASSERTS-PRE-EXISTING-PROTECTION, etc.)
  already treats a *comment's* claim as something to verify — this extends the same
  skepticism to a progress-log entry describing a *git action*, which is just as capable of
  being written before the action it describes actually completed.

## Architecture / Mechanism

Task worktrees for a given ClickUp task ID persist in the worktree pool
(`C:\projects\<repo>-<taskId>[-suffix]\`) across sessions. A TODO-dispatch session working
that exact task ID reuses (or creates) that worktree. If it dies between `git add` and
`git commit`/`git push` — plausible any time an orchestration session is killed mid-turn,
hits a token/time limit, or crashes — the worktree is left in a state indistinguishable from
"session still actively working" to a casual glance, but is in fact permanently abandoned
until something else looks at it. There is no lock file, no PID marker, no registry entry
required for a worktree to exist — `git worktree list` in the base repo is the only
authoritative inventory, and it says nothing about whether uncommitted content sitting in
one is fresh or dead.

## Implications for Jengo

- **When a REVIEW-dispatch session finds a task worktree already exists for the task it's
  reviewing** (via `git worktree list` in the repo's base checkout — cheap, should be routine
  before assuming "no local checkout exists, clone/checkout fresh"), always run `git status
  --porcelain` in it before treating it as just a stale checkout to ignore or delete. A
  non-clean status with HEAD matching the PR's live `headRefOid` is real, potentially
  verified, potentially load-bearing content — not noise.
- **File mtimes + current time is a cheap staleness signal**, not a definitive one: this
  instance was ~2.5 hours idle with no worktree-pool registry entry at all, which is a
  reasonable bar for "safe to treat as abandoned, not actively in-progress." A worktree
  modified in the last few minutes deserves more caution (possible live collision) before
  acting on its contents.
- **Independently re-verify before trusting orphaned work**, exactly as the review protocol
  already requires for any other unverified claim: re-run the build/test/lint the progress
  note claims passed, on the actual staged diff, before committing and pushing it — don't
  inherit "Verified: ..." prose from an abandoned session's own notes.

## Connections to Existing Knowledge

- `stacked-pr-base-deleted-auto-close-recovery.md` — same family of "a sibling session
  touched a PR's branch state in a way `gh pr view` alone won't show you the full picture
  of," but that pattern is about a branch's *base* disappearing after a merge; this one is
  about *uncommitted content sitting on top of* an otherwise-normal, still-open PR branch.
- `concurrent-worktree-dispatch-detection.md` — documents concurrent sessions racing on the
  same PR/task; this is the same root cause (two dispatches on one task ID) but manifesting
  as a *dead* concurrent session rather than a live race.
- `jengowork-migrated-task-comment-array-is-reverse-chronological.md` and the broader
  "claims-to-verify, not facts-to-inherit" family (DEFERRAL-TARGET CHECK, PRIOR-VERIFICATION-
  CLAIM'S OWN GROUND TRUTH NEVER RE-DERIVED CHECK) — this is the same discipline applied to
  a progress-log entry describing a git action instead of a code/data claim.

## Actionable Takeaways

1. Before starting a fresh checkout/clone for a REVIEW-dispatch task, check
   `git worktree list` in the repo's base checkout for one already named after the task ID.
2. If found, `git status --porcelain` it. A non-clean worktree whose HEAD matches the PR's
   live `headRefOid` may hold real unshipped work — read the staged diff and the unstaged
   `AGENT_PROGRESS.md` diff (if any) before deciding whether to commit it, discard it, or
   treat it as an active collision.
3. Never trust a progress-log entry's claim that a push already happened — `git log
   origin/<branch>..HEAD` (or comparing local HEAD against `gh pr view --json headRefOid`)
   settles it definitively in one command.
4. If the staged work is real and verified, re-run its own claimed verification yourself
   before committing/pushing it under the review session's own responsibility — same
   standard as merging any other PR.
