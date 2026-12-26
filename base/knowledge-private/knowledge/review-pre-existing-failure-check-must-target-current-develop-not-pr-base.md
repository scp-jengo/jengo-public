---
title: "Pre-existing failure" verification must target current origin/develop HEAD, not the PR's own base commit — a stale branch can fail tests develop has already fixed
source: task 869eh44ta review session, 2026-08-12, PR #939 (a client-platform)
type: pattern
date_integrated: 2026-08-12
tags: [code-review, verification-gate, git, a client-platform, testing, stale-branch]
relevance_to_jengo: Refines the review protocol's mandatory independent-verification step for "pre-existing failure" claims — the existing HEAD~1/base-commit detach technique can itself produce a false "confirmed pre-existing" result when the PR branch is stale.
---

# "Pre-existing failure" verification must target current develop, not the PR's own base

## Core Claims

1. A PR's own claim that N test failures are "pre-existing and unrelated to this change" needs
   independent verification against **current `origin/develop` HEAD**, not against the commit the
   PR branch happened to fork from. These are not the same target whenever the PR sat in review
   long enough for an unrelated sibling PR to merge a fix to develop in the meantime.
2. [[review-verify-pre-existing-failures-via-in-place-parent-checkout]] documents detaching to
   `HEAD~1` (the PR's own immediate parent) as the cheap default verification move. That technique
   is correct as far as it goes, but "reproduces at the PR's own base commit" only proves the
   failure predates *this PR's own diff* — it does NOT prove the failure is still present on
   develop today. If the PR's base is stale, `HEAD~1` can faithfully reproduce a failure that
   develop's current HEAD no longer has, making "pre-existing, confirmed" a **true-but-misleading**
   verdict: technically correct about the base commit, wrong about the actual merge target.
3. Applied on task 869eh44ta / PR #939 (WordPress sync verification job): the PR's own
   AGENT_PROGRESS note claimed 3 `ChangeTrackingServiceTests` failures were "pre-existing,
   timezone-dependent date-parsing tests... a file this PR never touches." Independently rerunning
   the actual test project against a **fresh clone of the PR branch** reproduced 5 (not 3) failures,
   deterministically, across repeated clean rebuilds. Rerunning the identical filter against a
   **fresh clone of current develop** passed 123/123, zero failures, also deterministically. The
   files most directly implicated (`ChangeTrackingService.cs`, `ChangeTrackingServiceTests.cs`)
   were byte-identical between the two branches — ruling out a regression in the PR's own diff —
   which left only one explanation: the PR branch was missing something develop already had.
4. `git log --oneline -10 origin/develop` immediately showed it: the top commit was
   `fix(869eh4y62): typed-date parser converted UTC-assumed dates to local time, breaking dedup
   (#940)` — merged to develop *after* PR #939 had branched off. `gh pr view 939 --json
   baseRefOid` confirmed the PR's base commit was the one directly before that fix. The PR wasn't
   introducing a regression at all; it simply hadn't merged develop back in since a sibling task
   (869eh4y62) fixed the exact bug class independently.
5. The fix was routine hygiene, not a rejection: `git merge origin/develop --no-edit` on the PR
   branch (clean auto-merge, only touched an unrelated file plus AGENT_PROGRESS.md), rebuild, full
   test re-run — 1731/1731 and 234/234, strictly better than the PR's own original claim. Pushed
   and merged normally. This matches CLAUDE.md's standing hard rule ("Always merge develop into
   branch before PR — never rebase") — the PR review surfaced that the rule simply hadn't been
   followed before opening the PR, most likely because the "prior session's unfinished WIP" this
   PR was built on top of predated PR #940 entirely.

## Key Concepts

- **Base-relative pre-existing vs. develop-relative pre-existing**: a failure can be genuinely
  pre-existing relative to a PR's own diff (nothing in the PR caused it) while simultaneously
  being *already fixed* on the actual merge target. Only the second framing matters for whether
  the PR is safe to merge as-is.
- **Byte-identical-files-but-different-results is the tell**: when the specific file(s) a failing
  test touches are provably unchanged between the PR branch and develop (`git diff <path>` empty
  both ways), yet the SAME filtered test run behaves differently, branch staleness (missing a
  fix merged elsewhere) is a much likelier explanation than nondeterminism — check
  `git log origin/develop` for a relevant recent fix before assuming flakiness.
- Distinct failure mode from [[a client-platform-integration-tests-blind-spot-wordpress-completeness-gate]]
  (a known, already-documented pre-existing gap) — this is a *stale-branch* pre-existing claim,
  which resolves by merging, not by recognition-and-move-on.

## Implications for Jengo

- When a PR claims "pre-existing failures," do the cheap `HEAD~1`-detach check first (per the
  existing pattern) — but if the count or specifics don't match what the PR claims, escalate to
  a full fresh-clone comparison: (a) fresh clone of the PR branch, clean build, run the full
  filtered test class; (b) fresh clone of **current `origin/develop`**, same filter. If develop
  passes clean and the PR branch doesn't, check `git log origin/develop` for a commit that lands
  after the PR's `baseRefOid` and touches the same subsystem — that commit is very likely the
  fix the PR branch is missing.
- The remedy in this case is almost always `git merge origin/develop --no-edit` on the PR branch
  (never rebase, never reject the PR for someone else's already-fixed bug), followed by a full
  re-verification with the ACTUAL current counts stated in the merge/approval comment — do not
  keep repeating the PR's own now-outdated pass count.
- This also means a PR author's own "verified: N/M pre-existing, unrelated" claim should be
  treated with extra scrutiny when the PR sat in review for any nontrivial window, or was built
  "on top of a prior session's unfinished WIP" (a phrase that's itself a signal the branch's base
  may predate recent develop activity) — both raise the prior odds of exactly this staleness gap.

## Connections to Existing Knowledge

- [[review-verify-pre-existing-failures-via-in-place-parent-checkout]] — the base technique this
  refines; that doc's `HEAD~1` detach is still correct and cheap as a first pass, but this doc
  adds the escalation path for when its result doesn't match the PR's own claimed numbers.
- CLAUDE.md hard rule 8 ("Always merge develop into branch — never rebase") — this is the
  concrete failure mode that rule exists to prevent; the review protocol should treat a stale
  branch as a routine, expected finding to fix in-session, not a defect to bounce back to `todo`.

## Actionable Takeaways

- Don't stop at "the claimed pre-existing files are unchanged between branches, so the claim must
  be right" — a byte-identical file can still behave differently if a DIFFERENT file it doesn't
  obviously depend on (here, a shared date-parsing utility) changed on develop after the PR
  branched. Verify against current develop's actual test results, not just diff the suspect file.
- When independent verification finds MORE failures than the PR claims (5 vs. the claimed 3),
  don't treat the discrepancy itself as evidence of dishonesty or a hidden regression — it can
  simply mean the PR's own pass count is now stale too (measured before an unrelated fix landed
  on develop, or before/after some other environmental drift). Re-derive the real number
  independently rather than trusting either the old claim or assuming the worst.
