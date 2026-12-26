---
title: Branch-reconciliation false positive, third variant — work landed through a staging branch (feature/foundation), not a squash merge
task: 3174 (jengo-cloud-workspace, 2026-09-10)
---

Task 3174 flagged `task/1167-architecture-dossier` as "3 ahead / 48 behind develop, no open
PR" on jengo-cloud-workspace. This is a THIRD distinct mechanism for the same false-positive
class already documented in
[[jengo-desktop-squash-merge-branch-reconciliation-false-positive-3173]] (squash merge) and
[[backlog-reconcile-ticket-vs-code-execute-directly-not-spec-3004]] (execute-not-spec pattern)
— worth telling apart because the verification command differs slightly.

## Mechanism: staged merge through an intermediate long-lived branch

This repo runs a `task/* -> feature/foundation -> develop` staging pattern (see
`jengo-cloud-workspace-foundation-pr-and-manual-deploy-1157.md`): small task branches merge
(real merge commit, not squash) into a long-lived `feature/foundation` branch first; that
branch is later merged into `develop` as one big "Sync: gereviewde stack (N PRs)" PR. Two real
merge commits sit between the task branch's tip and `develop`:

1. `task/1167-architecture-dossier` tip (`288b2486...`) merged into `feature/foundation` via
   PR #2's merge commit (`a7521fff...`).
2. `feature/foundation` tip merged into `develop` via PR #19's merge commit (`40852437...`).

`git merge-base --is-ancestor <branch-tip> origin/develop` → **false** (same false read as the
squash case) because the branch tip itself is never a literal ancestor of `develop` — only the
merge commits are, and only transitively (PR #19's merge commit has PR #2's merge commit as an
ancestor, not the raw task-branch commits directly... but git ancestry is transitive across
merge commits regardless, so checking the RIGHT commit is what matters).

## Verification recipe (variant of the 3173 recipe)

1. `gh pr list --repo <owner>/<repo> --state all --search "head:<branch>"` to find the PR.
2. `gh pr view <N> --json headRefOid,mergeCommit,baseRefName` — note `mergeCommit.oid` AND
   `baseRefName`. If `baseRefName` is NOT the reconciliation target (`develop`) but some other
   long-lived branch (here `feature/foundation`), this is the staged-merge variant, not a
   direct merge — don't stop at "merged into feature/foundation, not develop, so it's still
   unmerged relative to develop."
3. Find whether that intermediate branch was itself later merged into the target:
   `gh pr list --repo <owner>/<repo> --state all --search "head:<intermediate-branch>"`.
4. `git merge-base --is-ancestor <first PR's merge commit oid> origin/<target>` → true confirms
   the content is a real ancestor of the target branch, via the two-stage chain. (Checking the
   ORIGINAL task branch's own tip commit, per step 1 above, will read false even when this is
   true — always check the merge commit, never the raw branch tip, for this class of check.)
5. Spot-diff the PR's changed files between the branch tip and current target branch — expect
   identical or a strict superset (later commits may have refined the same lines further).

## Actionable takeaway

Same as 3173: resolve directly in the BACKLOG session (delete branch + one consolidating
comment + description rewritten as a resolution record), move straight past `refined` to
`review` (this repo's list has a `review` lane; the review-lane score gate also wants
`implementation_confidence` set, not just `intent_confidence`, confirming the same gate
behavior 3171 found). Don't write a merge/abandon spec for a fact-checkable git-ancestry
question — the investigation that resolves it already produces everything a future
implementer would need.

Distinguishing the staged-merge case from squash-merge matters because the fix for the
scanner itself would differ: a squash-merge check only needs the PR's own `mergeCommit`; a
staged-merge check needs to walk PR `baseRefName` one hop further if the immediate base isn't
the reconciliation target. Filed as a refinement to the same scanner-improvement candidate
3173 already named (not yet implemented — out of scope for a single reconciliation task).
