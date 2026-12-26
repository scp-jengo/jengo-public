---
title: A `VAR=$(grep -c ...)` assignment silently aborts a `bash -e` GitHub Actions step on zero matches, even after removing a naive `|| echo 0` fallback
source: task 869cekmjk (seo-god, PR #621, "Add Comprehensive Test Coverage")
type: pattern
date_integrated: 2026-08-03
tags: [github-actions, ci, bash, set-e, grep, static-analysis]
relevance_to_jengo: recurring CI-authoring gotcha across every repo Jengo writes/fixes GitHub Actions workflows for
---

# grep -c + set -e: a two-step bug, only the first step usually gets fixed

## Core Claims

1. `grep -c PATTERN file` always prints a count (including `0`), but exits with status `1`
   when the count is zero — this is standard `grep` behavior, not a bug in grep.
2. Every GitHub Actions `run:` step with a multi-line script defaults to `shell: bash -e {0}`
   (unless a workflow explicitly sets a different shell).
3. `VAR=$(grep -c PATTERN file)` is a simple command whose exit status is the substituted
   command's exit status. Under `set -e`, a non-zero status here aborts the whole script —
   silently, with **no error message printed**, because the script just stops at that line.
4. A common "fix attempt" for this only addresses half the bug: someone notices
   `VAR=$(grep -c PATTERN file || echo 0)` prints TWO lines when there are zero matches
   (grep's own `"0\n"` plus the `echo 0`'s `"0\n"`), which corrupts `$VAR` into a two-line
   string that breaks later numeric comparisons (`[ "$VAR" -gt "0" ]`) and `$GITHUB_OUTPUT`
   parsing. The fix for THAT (removing the `|| echo 0`) reintroduces the original abort bug
   from claim 3 — the assignment is bare again, and a zero-match run kills the script.

## The correct fix

Guard the ASSIGNMENT itself, not the count inside the substitution:

```bash
# WRONG (aborts under set -e on zero matches):
ERRORS=$(grep -c "error CS" analysis.log)

# WRONG (double-prints "0" on zero matches, corrupting $VAR):
ERRORS=$(grep -c "error CS" analysis.log || echo 0)

# RIGHT (assignment's own exit status is caught, captured count is untouched):
ERRORS=$(grep -c "error CS" analysis.log) || true
```

`|| true` after the closing `)` catches the failure of the *assignment as a whole* — it
does not run inside the substitution, so it never adds extra output. `grep -c`'s own
stdout (`"0"` on no match) is already the correct value; nothing else needs to produce it.

## Why the intermediate (still-broken) fix is easy to ship with confidence

The commit that ships the half-fix has a genuinely correct, well-reasoned comment
explaining why `|| echo 0` was wrong (the double-print/corruption issue) — and that
reasoning IS correct. But writing a clear explanation for why one failure mode was fixed
creates false confidence that the whole bug class is closed. The reviewer (or the same
agent, later) sees a thoughtful comment and moves on without asking "does the corrected
version still handle a completely-clean log with zero matches?" It does not — it now
fails differently (silent full-script abort instead of corrupted output), and that failure
is *harder* to diagnose because nothing prints: the CI log just stops mid-step with
`##[error]Process completed with exit code 1` and no indication of which line failed.

## How this was caught

PR #621's `static-analysis` GitHub Actions check kept failing (`mergeStateStatus: UNSTABLE`)
after a prior session's fix commit (`ab9ba3a`, "fix: grep -c + || echo fallback corrupts
GITHUB_OUTPUT on zero matches") had already landed. Reading the failed job's log showed the
build step itself succeeding, then a ~2-minute gap, then `##[error]Process completed with
exit code 1` with nothing printed in between — consistent with a `set -e` abort partway
through the parsing script, not a build failure. Reproduced locally in an isolated
`bash -e -c '...'` snippet using the exact 3-line assignment block from the workflow file
against a log with zero "error CS" lines — reproduced the exact silent-abort signature.
Applying `|| true` after each assignment (not inside) fixed it, confirmed against the same
local repro, then verified live: pushing the fix made the actual GitHub Actions run turn
green (`static-analysis: SUCCESS`, PR `mergeStateStatus: CLEAN`).

## Implications for Jengo

- Before trusting ANY CI-log "exit code 1 with no error text" signature as a build/test
  failure, check for a `grep -c`/similar "always prints, sometimes non-zero exit" command
  feeding a bare `VAR=$(...)` assignment upstream in the same `run:` block — this signature
  (clean-looking output, then a sudden unexplained stop) is a strong tell.
- When reviewing or fixing this class of bug, don't stop at "does this pass on today's
  failure case" (typically: analysis found N>0 issues, so `grep -c` succeeded and never
  triggered the bug). Explicitly test the **zero-match** path too — that's the path the
  original bug and the half-fix both mishandled, and it's exactly the path a clean/passing
  build takes.
- The general form of the guard (`VAR=$(cmd) || true`, not `VAR=$(cmd || fallback)`)
  applies to any command that (a) always produces valid stdout even in its "failure" case
  and (b) still returns non-zero for that case — `grep -c`, `pgrep -c`, `wc -l` on some
  shells, etc. Treat "prints a valid value but exits non-zero" as a distinct hazard class
  from "prints nothing and exits non-zero," since the former is much easier to mistake for
  already being safe.

## Connections to Existing Knowledge

- `github-actions-flush-left-heredoc-breaks-yaml-block-scalar.md` — a different class of
  GitHub Actions workflow authoring bug (YAML-layer, not bash-layer) that also survived
  multiple review cycles because reviewers checked the embedded script's logic but not the
  YAML structure/bash exit-semantics around it.
- `merged-pr-grep-verification-misses-wrong-test-assertions.md` — same meta-pattern: a
  fix that is locally correct on the axis it was built to address can still leave (or even
  reintroduce) a gap on an adjacent axis nobody re-checked.

## Actionable Takeaways

- When fixing a CI workflow's log-parsing script, always test both the "N>0 findings" path
  AND the "0 findings" (clean) path locally before pushing, not just the case the original
  bug report exhibited.
- Prefer `VAR=$(cmd) || true` as the standard idiom over any `|| echo default` variant
  inside a command substitution feeding a shell variable.
