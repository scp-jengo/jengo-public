---
title: Stacked-PR predecessor merges mid-session — retarget from the now-deleted branch to develop
source: task 869eft1jr (iam-system, "Passwordless email/SMS OTP login bypasses 2FA")
type: pattern
date_integrated: 2026-08-09
tags: [pr-dependencies, stacked-pr, git-worktree, github-cli, iam-system]
relevance_to_jengo: recurring orchestration pattern — any task that depends on a method/type only present on a sibling's still-open PR branch
---

# Stacked-PR predecessor merges mid-session — retarget from the now-deleted branch to develop

## Core Claims
1. When a task's own Definition of Done requires a method/type that only exists on a sibling's still-open PR branch (not yet on `develop`), the established pattern (`jengo-registry-machine/pr-dependencies.md`) is to branch off that sibling branch directly rather than block or re-implement the method.
2. That sibling PR can merge into `develop` at any point during the current implementation session — GitHub Actions/repo settings frequently auto-delete the head branch on merge, which silently invalidates the stacked branch as a PR base.
3. `gh pr create --base <deleted-branch>` fails with a confusing, content-shaped error — `"No commits between X and Y"` / `"Base ref must be a branch"` — that reads like a git-diff problem, not a "the base branch no longer exists" problem.
4. The fix is mechanical and low-risk: `git fetch origin`, `git merge origin/develop --no-edit` into the stacked branch (never rebase — house rule), resolve the resulting conflict (usually trivial — an AGENT_PROGRESS.md ordering conflict, since both branches already contain the same underlying source change), re-run the full verification suite, push, then retry `gh pr create` with `--base develop` instead of the deleted branch.

## Key Concepts
- **Stacked PR**: a PR whose `--base` is another open PR's branch instead of `develop`, used when the second PR's code depends on something only the first PR has added.
- **Branch auto-delete on merge**: a common GitHub repo setting (present on `owner/iam-system`) that deletes the head branch immediately after a PR merges — this is what turns a valid stacked base into a dangling ref.

## Key Relations
- Sibling PR status `review`/`open` at Step-0 time → stacked-PR strategy chosen → sibling PR merges before this session's own `gh pr create` → stacked base branch no longer exists → `gh pr create` fails opaquely → merge `develop` into the working branch and retarget.
- This is a race, not a design flaw: Step 0's "check predecessor status" snapshot can go stale purely from wall-clock time spent implementing (dotnet build/test + npm build/test easily takes 10+ minutes).

## Architecture / Mechanism
Detection: after `git push -u origin <branch>`, if the intended `--base` for `gh pr create` was a sibling's feature branch, first check it's still alive:
```
git ls-remote <repo-url> refs/heads/<predecessor-branch>
gh pr view <predecessor-pr-number> --repo <owner/repo> --json state,mergedAt
```
If `state == MERGED` (or `ls-remote` returns nothing for that ref), do NOT keep targeting the deleted branch. Instead:
```
git fetch origin
git merge origin/develop --no-edit
# resolve conflicts (both sides usually already have the shared source change —
# conflicts are typically only in append-style files like AGENT_PROGRESS.md)
# re-run full verification (build + tests, both backend and frontend if applicable)
git push
gh pr create --base develop ...
```

## Implications for Jengo
- Do not treat a `gh pr create` "no commits between X and Y" failure as a content problem worth debugging with `git log`/`git diff` — check the base branch's live existence and the predecessor PR's live state FIRST.
- The MANDATORY VERIFY-BEFORE-REPORT and PRE-POST RACE RE-CHECK habits already in the TODO-dispatch prompt cover ClickUp-side races; this is the GitHub-side equivalent — a live re-check of predecessor PR/branch state belongs immediately before the final `gh pr create`/`git push`, not only at Step 0.
- A second, unrelated but real bug was found and fixed in the same session as a byproduct of wiring `CompletePasswordlessLoginAsync` into a second controller (`OtpController`, mirroring `MagicLinkController` from the predecessor PR): `LoginPage.tsx`'s SMS OTP verify form had no `!twoFactorPending` guard, unlike the password-login form which already had one. The general lesson: when adding a *second* caller into an existing shared UI/state machine (here, the `twoFactorPending` state), audit ALL existing conditional-render guards for that state, not just the ones the first caller already exercised — a state that only had one entry point before can have gaps in guards nobody needed until now.

## Connections to Existing Knowledge
- `jengo-registry-machine/pr-dependencies.md` — the stacked-PR pattern this session followed (SEO God #625→#622, #631→#623 precedents).
- Zero-tolerance Rule 8 (always merge develop into branch, never rebase) — directly exercised here, and is exactly the right tool for this race too, not just for routine staleness.

## Actionable Takeaways
- Before the final `gh pr create` in any stacked-PR flow, re-verify the base branch is still alive with a cheap `git ls-remote`/`gh pr view` call — treat a merged/deleted predecessor as a signal to merge `develop` in and retarget, not as an error to route around.
- When wiring a second call site into an existing UI state (2FA prompts, error banners, multi-step forms), grep for every existing conditional render keyed on that state and confirm the new call site is covered by the same guards as the first — don't assume the first implementation's guards were exhaustive just because they worked for that one caller.
