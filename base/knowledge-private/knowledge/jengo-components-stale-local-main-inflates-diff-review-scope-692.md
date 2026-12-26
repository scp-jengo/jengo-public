---
name: jengo-components-stale-local-main-inflates-diff-review-scope-692
description: Reviewing a jengo-components PR with `git diff main` against a worktree's own (possibly stale) local main ref can show a hugely inflated, unrelated diff purely from repo churn — always trust `gh pr view --json files` / a freshly-fetched `origin/main` instead.
metadata:
  type: reference
---

**What happened (task 692, PR #32, <github-org>/jengo-components):** reviewing the "extract
IPaymentProvider + StripeProvider" PR, `git diff main -- COMPONENTS.md` inside the task's own
worktree (`jengo-components-692`) showed dozens of unrelated line changes — a VAT calculator row,
a node-api starter, an OCR pipeline row, several react/auth rows — none of which this PR touched.
This looked exactly like the SCOPE-CHECK / scope-mismatch trigger ("PR title describes only the
task, but the diff spans unrelated areas"). It wasn't: `gh pr view 32 --json files` had already
shown the true PR file list was 12 files, all billing- or progress-log-related. The worktree's
local `main` ref was simply stale — `jengo-components` runs 10+ concurrent extraction tasks at
once, each opening its own PR off `main` and merging within hours, so any worktree's local `main`
snapshot is out of date within the same session it was created. A 2-dot `git diff main` (or
against any stale local ref) conflates "what this PR changed" with "everything that landed on
main since this worktree's ref was last updated" — the second set can dwarf the first by 10-50x
in a repo this active.

**Why this matters:** `gh pr view --json files`/`gh pr diff` compute a proper merge-base (3-dot)
diff server-side and stay correctly scoped regardless of local ref staleness. A local `git diff
<branch>` is only as good as that local ref. In a low-churn repo the two rarely diverge enough to
matter; in `jengo-components` — an intentionally shared library extracted into by many parallel
tasks — they diverge constantly. Trusting the inflated local diff would have wrongly triggered a
scope-mismatch CHANGES REQUESTED verdict on an otherwise-clean, correctly-scoped PR.

**How to apply:** in `jengo-components` specifically (and any other repo known to have many
concurrent same-trunk PRs), always use `gh pr view --json files` (or `git fetch origin main` immediately
before diffing) as the scope-of-change source of truth, never a worktree's already-checked-out
local `main`/`develop` ref. This is a narrower, non-stacked variant of
[[stacked-pr-on-merged-predecessor-stale-diff-plus-concurrent-merge-gap-657]] — that doc covers a
PR stacked on an already-merged predecessor's branch; this is an ordinary PR branched straight off
main whose local base ref is merely out of date due to trunk churn, with the identical
false-scope-mismatch symptom and the identical fix (recompute against a freshly-fetched remote ref
or trust GitHub's own file list).

**Separately confirmed same session:** when the PR's branch actually was behind `origin/main`
enough to be CONFLICTING (not just stale-looking), the real conflict was isolated to
`AGENT_PROGRESS.md` (an append-only shared log — resolved as two entries, pure addition, no `-`
lines) — `COMPONENTS.md` itself auto-merged with zero conflict despite dozens of concurrent rows
changing, because each task's row edit sits on its own line. Merging `origin/main` in, rebuilding
(`dotnet build`/`dotnet test` on just the touched project), and re-pushing to the PR's own branch
name (never a renamed local branch) was sufficient — `gh pr view` correctly flipped from
CONFLICTING/DIRTY to MERGEABLE/CLEAN within ~10s of the push.
