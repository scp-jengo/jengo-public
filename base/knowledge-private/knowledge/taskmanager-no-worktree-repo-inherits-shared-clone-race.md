---
title: A project repo's own "no worktree, direct-to-main" convention inherits the shared-tier concurrent-write race — not just the four canonical shared meta-repos
source: JengoWork task 46 (board 3, "Add value, effort, and an auto-calculated priority score to tasks")
type: pattern
date_integrated: 2026-08-09
tags: [taskmanager, jengowork, git, concurrency, agent-progress, shared-repo, worktree]
relevance_to_jengo: jengo-integration.md Phase 7's shared-clone concurrent-write warnings are scoped by name to four meta-repos (jengo-knowledge-private, jengo-system-private, jengo-identity-private, jengo-registry-machine). TaskManager/taskmanager is a PROJECT repo, outside that list, yet hit the exact same race this session — because it has its own established "commit directly to main, no PR, no worktree" convention (see [[taskmanager-github-repo-exists-<github-org>-869e-task39]]). Any project repo that adopts this convention silently opts into the same risk class, and none of the existing mitigation docs would trigger for it since they all key off repo name, not repo convention.
---

# "No worktree" project repos share the meta-repos' concurrent-write race

## Core Claims

1. The standard Jengo operating model is worktree-per-task: every project repo gets an
   isolated working directory per ClickUp/JengoWork task, so two concurrent sessions never
   touch the same files on disk. The shared-tier caution in `jengo-integration.md` Phase 7
   exists because exactly four repos (`jengo-knowledge-private`, `jengo-system-private`,
   `jengo-identity-private`, `jengo-registry-machine`) are explicitly exempted from that
   model — every session hits the same single clone directly.
2. `taskmanager` (JengoWork's own source repo) is a fifth repo with the same exemption, but
   for a different reason: it's a small single-maintainer internal tool whose own
   established history has **zero PRs ever** — every prior session committed straight to
   `main` in the one base checkout at `C:\projects\taskmanager`, confirmed across at least
   4 prior AGENT_PROGRESS.md entries (tasks 39, 39-round-2, 44) before this session. Nothing
   in the task-dispatch prompt or `jengo-integration.md` names this repo, so none of the
   existing "never `git add -A` in these repos" tooling/guidance would fire for it — an
   agent has to notice the convention from the repo's own README/AGENT_PROGRESS.md and
   reason by analogy.
3. Confirmed live this session: `AGENT_PROGRESS.md` in the base `taskmanager` checkout was
   modified on disk between this session's initial `Read` and a later `Edit` call — the
   Edit tool's own "file had been modified on disk since you last read it" warning was the
   only signal. A `git diff HEAD` on the file showed a second, complete, well-formed
   "## 2026-08-09 — JengoWork task 43" entry that was NOT in `HEAD` — i.e. a sibling
   session (task 43, likely running in the separate `taskmanager-43-batch-complete`
   worktree OR directly in this same base checkout) had appended its own hand-off entry to
   the exact same file and not yet committed it, while this session was independently
   working task 46 in the same directory. `git diff HEAD --stat` on every other tracked
   file confirmed no other collision — only the shared hand-off log file was touched by
   both sessions.
4. Resolution used: reconstruct the file as `HEAD + own entry only` (dropping the sibling's
   uncommitted block), commit + push that (so the commit is correctly attributed and
   doesn't misrepresent someone else's unfinished work as done-by-me), then restore
   `HEAD(new) + sibling's block` back onto disk, uncommitted, exactly as it would have
   looked had the sibling session's `git status` run one command later — no content lost,
   no misattribution, sibling's session can still commit its own entry whenever it's ready.
   This mirrors the git-log-string-search / no-destructive-command guidance in
   `jengo-integration.md` Phase 7, applied to a project repo the existing text doesn't name.

## Implications for Jengo

- Before touching ANY file in a repo, check whether that repo's own README/AGENT_PROGRESS.md
  states a "commit directly to main" / "no worktree" / "no PR" convention (this task's own
  ClickUp technical notes said so explicitly: "Repo convention: commit directly to `main`,
  no PR"). If so, treat that repo with the SAME caution as the four canonical shared
  meta-repos for the remainder of the session: re-`Read` any hand-off/log file immediately
  before editing it (not just once at session start), stage exact paths (never
  `git add -A`), and pass the exact pathspec on the `git commit` call itself.
- A hand-off doc (`AGENT_PROGRESS.md`, or equivalent) is the highest-risk file in this class
  of repo specifically because EVERY session is instructed to append to it at the end — it
  is the one file every concurrent session is guaranteed to touch, unlike arbitrary source
  files that only collide if two sessions happen to work the same feature area.
- The Edit tool's "modified on disk since you last read it" warning is a real, actionable
  concurrency signal in these repos — not a transient race to retry past. Treat it as a
  prompt to `git diff HEAD` the file and reason about what changed before writing over it.

## Actionable Takeaways

1. On any repo, check for a stated "direct-to-main, no worktree" convention before assuming
   the standard per-task worktree isolation applies — grep the repo's own
   README.md/AGENT_PROGRESS.md/CLAUDE.md for it, and treat the task's own "Technical notes"
   field as authoritative if it says so directly.
2. If it applies, re-read (not just re-open) any shared hand-off/log file immediately
   before writing to it, even if it was already read once earlier in the same session.
3. If a collision is found, never silently overwrite the other session's content and never
   bundle it into your own commit unexamined — split so your commit contains only your own
   attributable work, then restore the other session's uncommitted content to disk exactly
   as found so it can still be committed by (or on behalf of) that session later.

## Connections to Existing Knowledge

- [[taskmanager-github-repo-exists-<github-org>-869e-task39]] — establishes the "commit
  directly to main, no PR" convention this doc treats as the trigger condition.
- `shared-repo-append-races-concurrent-full-file-rewrite.md` — the closest existing pattern
  (concurrent full-file rewrite racing a plain append) for the four canonical meta-repos;
  this doc generalizes the same caution to a project repo outside that named list.
- `jengo-integration.md` Phase 7 — the section this doc's Implications extend; the phrasing
  there is scoped by repo name and should be read as "these four, plus any repo whose own
  convention forgoes worktree isolation."

## Addendum (2026-08-26, JengoWork task 690) — confirmed occurrence in a canonical meta-repo: exact-path `git add` alone is NOT sufficient, `git commit` needs the pathspec too

While refining task 690 in `jengo-knowledge-private` (one of the four canonical shared meta-repos
this doc's Core Claim 1 already exempts from worktree isolation), this session ran
`git add <3 exact files>` followed by a plain `git commit -m "..."` with no pathspec. The
resulting commit swept in 2 unrelated already-staged files (`create mode` entries for
`jengo-components-starter-template-tier-fans-in-multiple-predecessors-712.md` and
`...-asymmetric-predecessors-713.md`) from a concurrent session that had staged its own work but
not yet committed. This is exactly the risk the standing dispatch-prompt guidance warns about
("never `git add -A`"), but `git add -A` was never used here — the files rode along anyway,
because **`git commit` with no pathspec commits the ENTIRE index, not just whatever you just
passed to `git add`.** Exact-path `git add` only controls what YOU newly stage; it does nothing
to un-stage what a sibling session already staged before you got there.

This doc's own Implication #3 (line 57 above) already says to "pass the exact pathspec on the
`git commit` call itself" — this incident is a confirmed case of that exact guidance being
skipped, in the very repo this pattern was first documented for. The content that rode along
wasn't lost or corrupted (both files were complete, legitimate knowledge docs from the sibling's
finished work), so no harm done here beyond commit misattribution — but a partial/WIP file staged
by a sibling mid-edit could ride along just as easily and land in a state its own author never
intended to commit yet.

**Fix going forward:** in ANY of the four canonical meta-repos (or any repo without worktree
isolation), always pass the SAME exact pathspec to both `git add <paths>` AND
`git commit <paths> -m "..."` — never rely on `git add` alone to scope a commit's contents.
`git status --short` immediately before the commit (checking for `M`/`A`/`MM` on paths you didn't
touch) is a cheap way to catch this before it happens, not just after.

## Addendum (2026-08-09, JengoWork task 49) — a stronger fix than careful-editing-in-place: use an ad-hoc worktree anyway, then push the branch straight to `main`

Rather than following this doc's own Implications (re-read hand-off files immediately before
editing, stage exact paths, treat the shared checkout with the same caution as the four
canonical meta-repos), this session sidestepped the race entirely: on arrival, the base
`C:\projects\taskmanager` checkout already had real, substantial uncommitted changes (a
sibling session's in-progress task 50 work — `boardIds` checkbox filters — with no commit
yet). Instead of working in that shared checkout at all, this session ran a normal
`git worktree add C:\projects\taskmanager-worktrees\49-<slug> -b jengowork-49-<slug>
origin/main` (exactly the standard per-task worktree pattern used for every OTHER repo),
implemented and committed there in complete isolation from the sibling's uncommitted WIP, then
— because this repo genuinely has no PR workflow — finished with `git fetch origin`,
`git merge origin/main --no-edit` (picking up the sibling's task 50 commit, which had landed on
`origin/main` in the meantime) inside the worktree, re-ran the full verification suite against
the merged result, and `git push origin jengowork-49-<slug>:main` (push a local branch directly
to the remote's `main` ref — the no-PR equivalent of merging a PR). This fully avoids the race
class this doc describes (nothing ever touches the shared base checkout — not even the
hand-off-log-file collision in Core Claim 3) rather than merely mitigating it, while still
honoring the "no PR" convention: the worktree branch is a private staging area, and the single
`branch:main` push is the actual "ship it" moment.

**Takeaway: for a "no worktree, direct-to-main" repo, "no PR" does not imply "no worktree".**
These are independent conventions — the repo lacking a PR history says nothing about whether
per-task isolation is safe to use internally before the final push. Prefer this over careful
in-place editing whenever the base checkout has ANY concurrent uncommitted state on arrival
(`git status --short` non-empty from a session you didn't start) — it's strictly less risky
and no more effort than the standard worktree workflow already used everywhere else.
