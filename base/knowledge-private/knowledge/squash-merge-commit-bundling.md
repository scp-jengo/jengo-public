---
title: Squash-merged PRs bundle all branch commits — verify before rebasing "just one commit"
source: Task 869cy8ah6 (seo-god media upload FK fix evaluation), 2026-04-18 session
type: pattern
date_integrated: 2026-04-18
tags: [git, github, squash-merge, orchestration, clickup-tasks, false-premise]
relevance_to_jengo: Autonomous orchestration tasks are often framed as "rebase commit X from branch B onto develop" based on a task-author's mental model of what a prior merged PR contained. If that PR was squash-merged, the author's mental model is usually wrong — the squash pulls in every commit on the branch, not just the one named in the task.
---

# Squash-merge commit bundling — the "only commit X shipped" false premise

## Core Claim

When a GitHub PR is merged with **squash-and-merge**, every commit on the feature branch at merge time is folded into one new commit on the base branch. The merge commit's message usually copies the PR title + first commit message, which makes it look like "only commit X shipped" — but the tree at that point contains every change from every commit on the branch. `git log --oneline <base>` will not show the individual commits. `git merge-base --is-ancestor <commit> <base>` will return false for any of the original commits, even though their contents are in `<base>`.

## Key Mechanism

- `git log --oneline develop -- <file>` shows the squash commit only.
- `git merge-base --is-ancestor bed05f0 origin/develop` → "NOT in develop" (because the SHA literally isn't — the content is).
- `git show <squash-sha> --stat` shows the full aggregate diff.
- `gh pr view <num> --json commits` is the authoritative list of what actually shipped — it lists all N commits on the branch at merge time.
- `git diff origin/develop <branch-commit> -- <file>` is the fastest decisive check: empty diff ⇒ content already on develop.

## The False-Premise Pattern in Orchestration Tasks

Task 869cy8ah6 described a workflow:
> "Parent task: 869cr0ute — original FK fix already shipped via PR #381 (commit 0270a02 `fix: repair media upload website foreign key`). Branch HEAD: 94a566d above bed05f0 `fix: surface media upload failures instead of returning silent 200`. Rebase bed05f0 onto develop."

The implicit claim: PR #381 shipped only the FK repair commit, so bed05f0's error-surfacing work is still unshipped and needs a new PR.

Reality, via `gh pr view 381 --json commits`: PR #381 contained **five** commits at merge time — the FK fix, nullable-reference cleanup, migration validation, **bed05f0 itself**, and a merge-from-develop commit. The squash-merge (0270a02) folded all five into develop. Frontend files on develop are byte-identical to bed05f0; backend MediaController.cs differs only by the subsequent PR #441 signature change.

The entire task was a no-op. Creating a PR would have been pure noise (and would have reverted PR #441).

## How to Apply

Before doing ANY rebase/cherry-pick work that assumes "only commit X from this branch shipped":

1. `gh pr view <PR#> --json commits,mergeCommit` — list every commit on the branch at merge time. If the list is longer than what the task claims shipped, stop and re-read.
2. `git diff origin/<base> <unshipped-commit> -- <files-it-touched>` — empty diff means the content is already on base despite the SHA mismatch. This is the fastest decisive check.
3. If the diffs are empty: won't-do, post evidence to ClickUp, move to `review` (never `done` — zero-tolerance rule #3).

## Connections to Existing Knowledge

- `feedback_misattributed_integration_tests.md` (auto-memory) — same family of "deliverable already shipped; don't open a new PR" pattern, but driven by a different trigger (out-of-scope failing endpoint vs. out-of-scope task premise).
- Zero-Tolerance Rule #3 (never move to `done`) — applies even in won't-do cases.

## Actionable Takeaway

When a task description cites specific merged commits and asks for a "focused rebase", treat the claim "only commit X shipped" as a hypothesis, not a fact. `gh pr view --json commits` is cheap. Use it before allocating a worktree.

## 2026-04-18 Extension — Watchdog-Fabricated Branch References

Task 869cy8am9 ("Evaluate & merge: Page Advisor apply sync feedback") added two new wrinkles to this pattern:

1. **Fabricated branch reference.** The task description said `Note: also covered in three-fixes branch. Compare and merge the best version.` No branch named `three-fixes` (or containing "three" / "fixes") exists in the repo. The phrase is a watchdog/LLM hallucination — it paraphrased the PR #395 commit message "Three bugs fixed" into a non-existent branch name. Always verify referenced branch names via `gh api repos/<owner>/<repo>/branches --paginate` before trying to check one out.

2. **3-dot compare misleads for squash-merged branches.** `gh api repos/<owner>/<repo>/compare/develop...<branch>` uses 3-dot comparison — it shows every change on the branch since the merge-base, even changes that are already on develop via a squash commit. For the 869ck7dt1 branch this reported `additions: 26, deletions: 2` for PageAdvisorService.cs — looked like unshipped work. Actual `diff` of the two trees (`gh api contents/<file>?ref=<each>` and `diff`) showed both files byte-identical (467 lines, zero diff). **Trust the tree compare, not the commit-range compare.**

Minimum decisive check for "is this branch's content already on develop":
```
gh api "repos/<o>/<r>/contents/<file>?ref=develop" -H "Accept: application/vnd.github.raw" > /tmp/dev.txt
gh api "repos/<o>/<r>/contents/<file>?ref=<branch>" -H "Accept: application/vnd.github.raw" > /tmp/br.txt
diff /tmp/dev.txt /tmp/br.txt
```
Exit 0 ⇒ the branch adds nothing new for that file regardless of what `ahead_by`/`behind_by` says.
