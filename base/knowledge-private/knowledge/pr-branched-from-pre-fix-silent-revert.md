---
title: PR branched from pre-fix index silently reverts merged fixes on merge
source: session 2026-04-18, ClickUp task 869cey30z (media upload bug)
type: pattern
date_integrated: 2026-04-18
tags: [git, regressions, code-review, orchestration, false-negatives]
relevance_to_jengo: Orchestration agents kept closing this task as "already correct in develop" for three sessions while the user kept reproducing the bug. The failure mode is structural, not a judgment lapse — and it recurs whenever parallel PRs overlap the same hunk.
---

# PR branched from pre-fix index silently reverts merged fixes on merge

## Core Claims

1. A PR whose base index predates a bugfix will overwrite the bugfix when it merges, even if the PR never touches the fixed lines intentionally — the three-way merge resolves in favor of the branch's older content if the surrounding context in the branch still matches the old pre-fix state.
2. "Verified clean in develop" is not a valid terminal state when a user is still reproducing the bug. The verification must include `git log --oneline <file>` to detect a revert commit after the fix commit.
3. Prior orchestration agents on this task (2026-03-12, 2026-04-14, 2026-04-17) each looked at develop HEAD, saw the structure they expected, and declared the task correct — none of them checked whether the fix-commit's diff was still present.

## Key Concepts

- **Silent revert**: a merge that reintroduces previously-fixed code without a `Revert commit X` message. No one reads the diff because it's buried in an unrelated PR.
- **Pre-fix base**: the branch was created before the fix landed on the target branch, so its "unchanged" version of the file IS the pre-fix version.
- **Regression detector**: `git log --oneline <file>` shows every commit touching the file; any commit landing AFTER the fix commit is a candidate reverter.

## Architecture / Mechanism

Concrete sequence from task 869cey30z:

- Apr 15 00:01 — commit `e98c517` merges to develop, fixing the media upload bug (move FormData build before file input reset).
- Apr 16 17:06 — commit `bed05f0` on branch branched from pre-`e98c517` develop merges. It intentionally touches the same function to add a `response` variable and error-surfacing logic, but its context lines around the fix still match the pre-fix layout. Three-way merge resolves cleanly and silently drops the `e98c517` reordering.
- Apr 16 17:22 — PR #381 (`0270a02`) merges this to develop.
- The bug is back. No one notices because no one expects PR #381 to affect media upload.

## Implications for Jengo

1. When an orchestration agent hits an "already shipped in develop" decision AND the user has re-opened the task with a fresh repro, do NOT close the loop on code inspection alone. Run `git log --oneline <file>` against develop and check whether any commit merged AFTER the alleged fix commit.
2. The "already-shipped check" (feedback memory `evaluate_merge_already_shipped.md`) needs a companion check: "was it UN-shipped since?".
3. Recommend a rule: when a bug is reported re-occurring on a file that has a prior merged fix, always diff current `HEAD:path` against `fix-commit:path` for that specific function. If the diffs differ, the fix regressed.

## Connections to Existing Knowledge

- Related feedback: `feedback_evaluate_merge_already_shipped.md` (scope diff to task's own files) — extend with: also verify the fix is still present, not just present-at-some-point.
- Related feedback: `feedback_orchestrator_review_requeue_loop.md` — this is the other failure mode where the "already shipped" conclusion keeps firing. This memory documents the inverse case: when "already shipped" was WRONG and the loop should have re-opened.

## Actionable Takeaways

- Add a check to the orchestration flow: before declaring a user-reported regression "already fixed", run `git log --oneline origin/develop -- <path>` and eyeball for a merge commit landing after the fix commit. If found, `git show <merge>:<path>` and confirm the fix is still present.
- When a fix commit's message says "Fix X — FileList reset before FormData" and a later commit's message is unrelated (e.g. "surface upload failures"), do NOT assume the later commit preserved the fix. Read the merged result.

## Knowledge Graph Additions

- Node: silent-revert (failure mode)
- Edge: silent-revert → regression (causes)
- Edge: already-shipped-check → silent-revert (blind spot)
- Edge: pre-fix-branch → silent-revert (enables)
