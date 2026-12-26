---
title: A stacked PR's base branch squash-merging mid-session is a clean git rebase --onto, not a redo
source: JengoWork task 1135 (board 3, taskmanager, "Unify TaskEditor and BatchReview")
type: pattern
date_integrated: 2026-09-01
tags: [taskmanager, jengowork, git, pr-dependencies, rebase, stacked-pr]
relevance_to_jengo: extends jengo-registry-machine/pr-dependencies.md's stacked-PR guidance
  with the specific recovery step for the case that guidance doesn't cover — the sibling base
  merging (squashed) WHILE the stacked branch is still mid-implementation, not after.
---

# Stacked-PR base squash-merges mid-session: `git rebase --onto` recovers cleanly

## Core Claim

Task 1135 needed to touch `BatchReview.tsx`/`TaskEditor.tsx`/`MarkdownEditor.tsx` — the exact
same files an already-open sibling PR (#34, task 1033) was mid-review on. Per
`pr-dependencies.md`'s own precedent family (coachingplatform PR #27 stacked on #26, SEO God
#625 stacked on #622), the right call for a genuine file-content dependency (not just a
"feels like it" runtime one — see the migration-chain-series doc's caution) was to build the
new branch directly on top of the sibling's still-open head (`git worktree add ... -b
jengowork-1135-taskdetailpanel origin/jengowork-1033-clickable-links`), inheriting its
`MarkdownEditor` `editable` prop and BatchReview's textarea→MarkdownEditor conversion instead
of redoing them and guaranteeing a conflict whichever PR merged second.

**What none of the existing stacked-PR docs covered:** partway through implementation (during
live Playwright verification, unrelated to this branch), a concurrent REVIEW-dispatch session
reviewed and **squash-merged** PR #34 into `develop`. This is worse than the ordinary "base
still open" case `pr-dependencies.md` plans for, because a squash merge produces ONE new commit
on `develop` whose SHA has no ancestry relationship to the original branch's commits at all —
`git merge-base --is-ancestor <old-base-sha> origin/develop` returns false, and `gh pr create
--base <old-branch-name>` fails outright once the branch is deleted post-merge (`"No commits
between X and Y"`, `"Base ref must be a branch"`) — a naive `git merge origin/develop` at that
point looks like it needs to resolve every one of #34's changes AGAIN as a "conflict" against
develop, even though the content is identical.

**The clean recovery:** `git rebase --onto origin/develop <old-base-sha> <own-branch>` — replay
only the commits between the old base and HEAD (in this case, exactly 1 own commit) directly
onto the new `develop` tip, discarding the now-squashed intermediate commits entirely. Because
the squashed commit on `develop` has byte-identical file content to what the branch was already
built against, this rebase applied with **zero conflicts** — confirmed via `git diff
origin/develop --stat` afterward showing only the branch's own intended files, and a full
rebuild (`tsc -b && vite build`, `dotnet build`, `vitest run`) passing clean immediately after.

## Architecture / Mechanism

```bash
# Detect the base branch is gone / PR create fails:
gh pr create --base jengowork-1033-clickable-links ...
# → "No commits between jengowork-1033-clickable-links and jengowork-1135-taskdetailpanel"
# → "Base ref must be a branch"

gh api repos/<owner>/<repo>/branches/jengowork-1033-clickable-links
# → 404 "Branch not found" (deleted post-squash-merge)

gh pr view 34 --json state,mergedAt   # confirms MERGED

# Recover: rebase the branch's own unique commits onto the new develop tip.
git fetch origin
git rebase --onto origin/develop <old-base-commit-sha> <own-branch>
# old-base-commit-sha = the commit your branch was originally created FROM
# (git log --oneline <own-branch> — the last commit before your own first commit)

git diff origin/develop --stat   # sanity check: only your own files should show
git push --force-with-lease origin <own-branch>:<own-branch>
gh pr create --base develop ...
```

## Implications for Jengo

- When opening a PR fails with `"No commits between X and Y"` / `"Base ref must be a branch"`
  right after a stacked branch's base looked fine minutes earlier, check the base PR's live
  state (`gh pr view <N> --json state,mergedAt`) before assuming a transient GitHub indexing
  glitch — a concurrent session merging it is a real, fast-moving race on an active repo.
- `git rebase --onto <new-base> <old-base-sha> <branch>` (NOT `git merge origin/<base>`) is the
  right tool specifically because the old base was squash-merged — merging would re-present
  every line of the now-squashed commits as a fresh diff to resolve, while rebase-onto discards
  them cleanly since they're superseded by the one new squash commit already on the new base.
- Always re-verify (full rebuild + test suite) after this kind of rebase before pushing — a
  clean rebase (no reported conflicts) does not by itself prove the resulting tree is correct,
  only that git found no textual overlap to flag.
- This is now the concrete addendum to add to `pr-dependencies.md`'s stacked-PR guidance: plan
  for "the base squash-merges out from under me mid-session" as a normal, recoverable event, not
  an edge case that requires abandoning and redoing the diff.

## Connections to Existing Knowledge

- `jengo-registry-machine/pr-dependencies.md` — the general stacked-PR-on-open-sibling pattern
  this extends (coachingplatform #26/#27, SEO God #622/#625).
- `verify-migration-chain-fix-against-unmerged-predecessor-throwaway-worktree.md` — the
  contrasting case where stacking on an unmerged sibling is explicitly the WRONG call (no real
  file-content dependency, just a runtime one); this task's dependency was genuine (same lines
  of the same files), which is what justified stacking in the first place.
- `taskmanager-tiptap-link-explicit-config-readonly-editable-1033.md` — PR #34's own
  implementation (the branch this task was originally stacked on).
- `taskmanager-1135-consolidation-ticket-fixes-parity-gap-structurally.md` — this task's own
  refinement doc; see its Outcome addendum for what shipped.
- `watchdog-live-concurrent-session-detection-before-worktree-edit.md` (Occurrence 16, same
  day) — the REVIEW-dispatch session that merged PR #34 separately documented finding this
  task's own worktree live-edited mid-review; the two sessions' timing lines up with the merge
  observed here.
