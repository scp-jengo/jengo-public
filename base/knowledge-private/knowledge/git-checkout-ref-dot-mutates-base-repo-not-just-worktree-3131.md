---
title: "git checkout <ref> -- . mutates the shared BASE REPO working tree too, not just a worktree during PR review — a recurrence in a new context"
source: JengoWork task 3131 (a client Insights), 2026-09-17
type: pattern
date_integrated: 2026-09-17
tags: [git, base-repo, worktree-discipline, tooling-hazard]
relevance_to_jengo: recurrence of an already-documented mistake, in a context (base-repo read-only investigation) the existing writeup didn't cover
---

# `git checkout origin/<branch> -- .` overwrote the shared base repo's working tree during read-only investigation

## Core Claims

1. While re-measuring an inline-style count against `origin/develop` (wanting to see current file content, purely for reading), I ran `git checkout origin/develop -- .` directly in the shared BASE REPO (`C:/projects/a client-platform`, detached HEAD, no worktree suffix) intending it as a fast way to sync the working tree for `grep`. It is not read-only: it immediately overwrote 108 files' working-tree content to match `origin/develop`, while leaving HEAD unmoved — `git status` then showed a large "modified" list that looked exactly like uncommitted work in progress.
2. This is the same underlying mistake as `git-checkout-other-ref-path-overwrites-worktree-during-diff-verification.md` (task 869efxnga) — but that writeup's title and examples are scoped to a WORKTREE during PR review. It never explicitly named the BASE REPO as an equally (more) exposed target, and the mistake recurred anyway, on a plain investigative "let me look at current develop" step that didn't pattern-match as "PR review comparison" in the moment.
3. The blast radius here is worse than the worktree case: a project's base repo (`C:/projects/<repo>`, no task-ID suffix) is explicitly the ONE clone every concurrent session on this host treats as a stable, read-only reference point (`git worktree list`, `git log`, `git show <ref>:<path>` are all expected to be safe there) — per the Operating Model's own "Worktree-first — never edit base repos directly" rule and Zero-Tolerance Rule 5. A worktree mutation only risks the one task using it; a base-repo mutation risks every concurrent session that reads it.

## Key Concepts

- **"I just want to look at what's on origin/X" is the exact moment the risk is highest**, because the intent is genuinely read-only and `git checkout <ref> -- <path>` LOOKS like a preview/diff operation from its name — it is not. It stages `<ref>`'s content into the working tree immediately, with no confirmation, silently overwriting whatever was there.
- **The safe equivalents are `git show <ref>:<path>` (single file, prints content) and `git diff <ref> -- <path>` (comparison, no mutation) and `git grep <pattern> <ref> -- <glob>` (search a ref's tree without checking anything out).** All three were available and sufficient for the actual goal (grepping current inline-style counts) — `git checkout` was never necessary here, the investigation could have used `git grep`/`git show` from the very first command.
- **Recovery is possible and safe when the base repo is on a detached HEAD with no real uncommitted work**, but it must be verified, not assumed: confirm `git diff origin/<ref> --stat` (working tree vs. the ref you just checked out) is empty (proves the checkout succeeded and nothing else changed), confirm `git diff HEAD origin/<ref> --stat` matches exactly the "modified" file list from `git status` (proves the "modifications" are 100% explained by the checkout, not pre-existing WIP), and check `git reflog` for anything alarming before running `git reset --hard HEAD`. All three checks agreeing is what makes the reset safe — skipping them and resetting anyway risks discarding a genuinely different concurrent session's uncommitted work if the repo happened not to be clean beforehand.

## Architecture / Mechanism

What happened, in order:
1. `git checkout origin/develop -- .` run in `C:/projects/a client-platform` (base repo, detached HEAD at an older commit, 197 commits behind `origin/develop`).
2. `git status --short` immediately after showed ~108 files as modified — indistinguishable at a glance from real in-progress work.
3. Caught immediately by recognizing the base-repo-editing rule applied here too, before any commit or further destructive step.
4. Verified safety of reverting: `git diff origin/develop --stat` → empty (working tree now exactly matches origin/develop, confirming the checkout did exactly what it says and nothing else). `git diff HEAD origin/develop --stat` → same 108-file list as `git status`, confirming the "modifications" are fully explained by the ref difference, not extra WIP. `git reflog -5` → normal prior history (checkouts, a fast-forward pull), nothing indicating a stash or in-progress rebase.
5. `git reset --hard HEAD` restored the base repo to its original clean detached-HEAD state. All further investigation for the rest of the session used `git grep <pattern> origin/<ref> -- <glob>` and `git show <ref>:<path>` instead — genuinely read-only, no repeat risk.

## Implications for Jengo

- The existing knowledge doc's mitigation (`git diff`/`git show` instead of `git checkout <ref> -- <path>`) is correct and sufficient — the gap was in RECOGNIZING the trigger context, not in the fix itself. "I want to see what's on develop" during ordinary pre-implementation investigation is just as much a trigger as "let me compare this PR branch's file to develop" during review — the existing writeup's PR-review framing didn't surface as relevant here until after the mistake.
- Generalize the trigger condition to: any time the plan is "look at another ref's version of a file/directory," in ANY repo location (base repo OR worktree), for ANY reason (review comparison, pre-implementation research, staleness check) — never reach for `git checkout <ref> -- <path>`. Reach for `git show`/`git diff`/`git grep` by default; there is no legitimate read-only reason to use `git checkout <ref> -- <path>` at all.
- A base-repo mutation is higher-stakes than a worktree mutation and deserves at least as much caution as the MECHANICAL GATE already applies to Edit/Write calls before touching a worktree — but that gate only checks Edit/Write tool calls, not Bash-issued git commands that mutate a working tree. This class of mistake (a Bash `git checkout`/similar mutating command run against the base repo) is not caught by the existing Edit/Write-scoped gate at all.

## Connections to Existing Knowledge

- `git-checkout-other-ref-path-overwrites-worktree-during-diff-verification.md` (task 869efxnga) — the original writeup of this exact command's danger; this entry is a same-command recurrence in a broader trigger context (any investigation touching another ref, not just PR review) and a worse-blast-radius location (base repo, not worktree).

## Actionable Takeaways

- Never run `git checkout <ref> -- <path>` for any read-only/investigative purpose, in any repo location. Use `git show <ref>:<path>`, `git diff <ref> -- <path>`, or `git grep <pattern> <ref> -- <glob>` instead — all three are non-mutating and cover every legitimate "what does this ref's version look like" need.
- If a base-repo mutation is discovered: before resetting, confirm via `git diff <the-ref-you-checked-out> --stat` (should be empty) and `git diff HEAD <the-ref> --stat` (should match `git status`'s modified list exactly) that the "changes" are fully explained by the checkout and nothing else — only then is `git reset --hard HEAD` safe.
