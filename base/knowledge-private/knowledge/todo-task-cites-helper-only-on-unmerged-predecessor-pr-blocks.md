---
name: todo-task-cites-helper-only-on-unmerged-predecessor-pr-blocks
description: A TODO task whose Fix section names a specific helper function "added in PR #N" is structurally blocked while PR #N is still open, even if PR #N is healthy/mergeable and at review — duplicating the helper risks a fatal redeclare conflict, and stacking on the open branch tangles the diff.
metadata:
  type: pattern
---

## What happened

Task 869ecbtnk ("Per-template internal links still drop locale prefix") instructed: "apply the
`bi_locale_url()` helper added in functions.php (PR #770) to each of these call sites, the same
way header.php/footer.php were fixed." PR #770 (predecessor task 869ebn591) was open, at
`review`, and — after polling `gh pr view --json mergeable` 3-4 times to rule out a transient
`UNKNOWN` (it briefly returned `CONFLICTING` once, then settled to `MERGEABLE` on every
subsequent poll) — confirmed healthy and mergeable. But it was not yet merged to `develop`.
`bi_locale_url()` only existed on branch `fix/869ebn591-language-authoritative-source`; a plain
`git grep bi_locale_url origin/develop` returned nothing.

## Why this is a real block, not just caution

The existing UPSTREAM-DEPENDENCY short-circuit treats an upstream task at `review` as
"terminal-success" and does not block on it alone. But the PROSE-DECLARED PREDECESSOR clause
carves out an exception: independent, non-conflicting scope is *still* blocked when the task's
own acceptance criteria are structurally unmeetable until the predecessor's code — not just its
ClickUp status — lands. This is exactly that case: the Fix section names a concrete symbol that
must already exist in the target file before the described edit is even syntactically possible
to apply cleanly against `develop`.

Two tempting workarounds were both rejected:
1. **Duplicate the helper** into a develop-based branch (I already knew its exact body from
   reading the PR-770 branch). Risk: when PR #770 eventually merges, `functions.php` would carry
   two definitions of `bi_locale_url()` — a PHP fatal "cannot redeclare function" error if the
   merge doesn't happen to conflict textually, which is a worse failure mode than an ordinary
   merge conflict because it can pass a silent/no-conflict merge and only blow up at runtime.
2. **Stack my branch on PR #770's branch** instead of `develop`. Risk: my PR's diff against
   `develop` would include all of PR #770's still-unreviewed changes, tangling two independent
   reviews and making the diff unreviewable until #770 resolves — plus it would require re-basing
   my work once #770 actually merges.

## How to apply

When a TODO task's Fix/implementation section names a specific function/class/constant "added
in PR #N": before writing any code, `git grep` for that exact symbol on the *target base branch*
(usually `origin/develop`), not on the predecessor's branch. If it's absent and PR #N is still
open (regardless of how close to merging), treat this as the PROSE-DECLARED PREDECESSOR
unmeetable-AC case: post one comment naming the missing symbol + PR #N's live state, set status
to `blocked`, and do not implement. Do not attempt to "help" by merging PR #N yourself unless you
are the one actually assigned to reviewing it — that bypasses whatever review scrutiny the
predecessor was deliberately split out to preserve (869ecbtnk's own description said as much:
"filed... to keep that PR reviewable instead of bundling a much larger, riskier sitewide diff").

## Connections
- [[refinement-artifacts-on-open-predecessor-pr]] — same "artifacts live on the open PR's head
  ref, not develop" fact, but for *refinement*-time verification (grep the right ref to write an
  accurate spec) rather than *TODO-execution*-time blocking (whether to implement at all).
- [[a client-change-model-transitive-predecessor-chain]] — another a client predecessor-chain case,
  but about a stale problem statement, not a missing-symbol implementation gate.
- [[todo-task-safe-to-duplicate-unmerged-predecessor-mechanism-when-conflict-is-textual-not-silent]]
  — generalizes the reason duplicating `bi_locale_url()` was unsafe (a global symbol whose two
  independent definitions could merge without a textual conflict) into a decision test, and gives
  the counter-example: a fixed single-insertion-point edit (same line in both branches) is safe to
  duplicate because the merge conflict is guaranteed, never silent.
