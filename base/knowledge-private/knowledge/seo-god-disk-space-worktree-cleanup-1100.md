---
title: Orchestration host disk-full recovery — untrack build binaries + prune 50 stale worktrees (seo-god)
source: task 1100 (JengoWork board 1), 2026-08-31/09-01
type: discovery
date_integrated: 2026-09-01
tags: [disk-space, worktrees, seo-god, infrastructure, windows, git]
relevance_to_jengo: this exact failure mode (C: drive going from "critically low" to a single-digit-MB crisis within hours) recurs on this host and will recur again on other heavily-worktreed repos
---

# Orchestration host disk-full recovery — seo-god build binaries + worktree pruning (task 1100)

## Core Claims

1. Disk state can degrade far faster than a task description captures — task 1100's own description cited 3.90GB free (2026-08-31), but by the time this session started the very next day the host was down to **85-100MB free**, close enough to zero that some `git worktree remove` calls started producing transient filesystem errors before recovering as space was freed mid-run.
2. Two independent, additive fixes closed the gap: (a) untracking 209 accidentally-committed `.NET` publish binaries (~78MB) from `backend/publish/` via `.gitignore` + `git rm -r --cached`, and (b) removing 50 of 74 stale `seo-god-*` worktrees on the host (48 confirmed MERGED via live PR state, 2 confirmed CLOSED-not-merged, both counting as safe per the task's own DoD wording "merged/closed worktrees removed").
3. **"Missing remote branch" alone is a filter, not proof of safety** — cross-referencing against `gh pr list --repo <owner/repo> --state all --search "<taskId>"` per branch (or a single bulk `gh pr list --state all --limit 2000 --json ...` dump joined by `headRefName`, far cheaper than N individual calls) is what actually justifies removal. Of 51 branch-deleted worktrees, 48 had a MERGED PR, 2 had a CLOSED (never merged) PR, and 1 (`seo-god-wp-multisite-link`) had **no PR at all** — that last one turned out to hold a real, substantial uncommitted diff (modified controller/frontend files + a new test file), correctly left untouched per the ABANDONED-WIP-NO-PR protocol.
4. **`git worktree remove --force` on a worktree containing `node_modules`/`bin`/`obj` is genuinely slow on Windows, not just large** — a single node_modules removal (300+ top-level packages) can take 5+ minutes even when the disk has headroom, apparently due to per-file NTFS deletion overhead compounded by a near-full volume. A 48-item removal batch took roughly 45 minutes wall-clock. Symptom while waiting: the `git.exe` PID stays constant across polling intervals during a single slow deletion (not stuck — files are visibly disappearing under a live `find`/`ls` re-check) and changes to a new PID once it moves to the next worktree. Use that PID-change signal, not just "no new output," to distinguish "still working" from "actually hung."
5. `gh pr view <PR> --json statusCheckRollup` showing every check FAILURE within ~3 seconds of `startedAt` is a strong signal of an infra-level failure, not a real test failure — `gh run view <runId> --repo <owner/repo>` surfaced the actual cause: `"The job was not started because recent account payments have failed or your spending limit needs to be increased."` This matches the already-known pre-existing GitHub Actions billing gap on this repo (see `seo-god-github-actions-billing-failure-vs-real-ci-failure-764.md`) — don't diagnose a same-day PR's all-red CI as a regression from the diff itself without checking the annotation text first.

## Key Relations

- Low disk space on this host directly causes `git worktree add` failures (confirmed precedent: tasks 1097/1098) — freeing space is a structural prerequisite for other tasks on heavily-worktreed repos, not just housekeeping.
- A worktree's remote branch being deleted is *correlated* with, but not equivalent to, its PR having merged — GitHub's branch auto-delete-on-merge setting explains most of the correlation, but a manually-closed (never merged) PR also gets its branch deleted the same way, and an abandoned local branch that never had a PR opened also disappears from `git ls-remote` the same way if it was never pushed. All three need to be distinguished before deleting.
- Windows NTFS deletion of many-small-file trees (`node_modules`, `.NET` `bin`/`obj`) is slow independent of total byte size — file *count* drives wall-clock time more than disk *volume* does.

## Implications for Jengo

- When a task says "N worktrees have no matching remote branch, remove them," budget real wall-clock time for the removal itself (tens of minutes for dozens of worktrees), not just the classification step. Run removal as a background loop and poll with increasing intervals rather than blocking synchronously — this task's own "HEADLESS SESSION WARNING" against backgrounding *implementation* work does not apply to a mechanical, already-fully-decided batch deletion; only genuinely uncertain/creative work needs to stay foreground.
- Before declaring a removal batch "stuck," re-check via a live filesystem read (`find <dir> -type d -iname node_modules` or `ls <dir> | wc -l`) rather than trusting only the loop's stdout — files disappearing mid-`find` (producing `No such file or directory` errors on subsequent path segments) is itself positive evidence of active deletion, not a bug.
- Bulk-fetching `gh pr list --state all --limit 2000 --json number,headRefName,state,mergedAt,url` once and joining locally by branch name is far cheaper (1 API call) than checking each worktree's branch individually (N calls) — use this pattern for any future "cross-reference N branches against their PR state" task.

## Connections to Existing Knowledge

- [[seo-god-github-cli-tokens-revoked-pr-creation-blocked]] — same vault entry token used here to authenticate `gh` after the keyring `owner`/`<ci-account>` accounts both 401'd.
- [[seo-god-github-actions-billing-failure-vs-real-ci-failure-764]] — same billing-failure CI signature reconfirmed on this PR (#808).
- [[sparse-checkout-worktree-workaround-for-disk-full-host-1097]] — the workaround used by sibling tasks 1097/1098 while this root-cause task was still open.

## Actionable Takeaways

- `seo-god-wp-multisite-link` worktree (real uncommitted WordPress multisite-link work: `WordPressController.cs`, `WpCallbackPage.tsx`, `WpConnectPage.tsx`, `vite.config.ts`, plus a new test file, 210 commits behind `develop`) still needs a human/agent decision — finish it, extract just the useful parts, or discard. Left untouched by this task; flagged in the JengoWork comment.
- The 23 worktrees whose branch is still present on the remote were left untouched per the task's explicit scope — they may still be worth a follow-up pass (several show a MERGED PR verdict despite the branch surviving, meaning `--delete-branch` wasn't used on those merges) but that's a separate task, not silently expanded scope here.
