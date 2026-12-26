---
title: Lango authorized_keys drift classifier — a strictly-more-restrictive option change is mislabeled "Weakened"
source: JengoWork task 3143 (board 64, Lango), REVIEW session, 2026-09-16
type: pattern
date_integrated: 2026-09-16
tags: [lango, security-review, diff-classifier, set-comparison, authorized_keys]
relevance_to_jengo: reusable review checklist item for any future drift/diff classifier Jengo reviews or builds — the same set-comparison shape recurs any time "what changed" is derived from a symmetric set-equality check
---

# Lango authorized_keys drift classifier — a strictly-more-restrictive option change is mislabeled "Weakened"

## Core Claims

1. PR #18 (task 3143) implements `AuthorizedKeysReconciler.Reconcile`, which classifies drift
   between the `authorized_keys` line Lango issued and what a target actually has into
   `Missing` / `Weakened` / `Unmanaged` / `Unreachable`.
2. The `Weakened` classification fires on `!expectedOptions.SetEquals(actualOptions)` — ANY
   asymmetric difference between the issued option set and the actual option set, not just a
   loss of restrictions.
3. A hand-edit that ADDS a restriction Lango never issued (e.g. appending `from="<ip-address>"` to
   further scope the source IP) is therefore also reported as `Weakened`, even though the line
   is objectively MORE restrictive than what Lango issued, not weaker.
4. This is a labeling-accuracy gap, not a missed-detection bug: the change is still correctly
   flagged as drift (SetEquals is false either way) and the `Detail` field distinguishes "lost"
   vs "gained" options in its text — an admin reading the detail string gets the right picture,
   just under a class name that can read as backwards for the gained-only case.

## Key Concepts

- **Symmetric set-difference vs. directional classification**: `SetEquals` (or any
  symmetric-difference check) tells you THAT two sets differ, never in which DIRECTION they
  differ. A classifier that names the result after only one direction ("Weakened") is making an
  implicit claim about direction that the underlying comparison doesn't actually support.
- **Superset-only change**: when `actualOptions` is a strict superset of `expectedOptions` (every
  expected option present, plus more), the change is strictly more restrictive, not weaker — but
  `SetEquals` still returns false, so a same-bucket classifier still fires.

## Key Relations

- This is the mirror image of the ROLLBACK-ASYMMETRIC-EXCLUSION-LIST and
  FAIL-OPEN-DEFAULT-ON-EXISTING-RECORDS review checks already in the org's review protocol: those
  catch a classifier/gate treating two DIFFERENT states as the same (silently), this one is a
  classifier treating two DIFFERENT directions of change as the same NAME while still correctly
  flagging both as drift.
- Low severity here specifically because ADR 0019 treats the exact issued line as mandatory
  (not "at least this restrictive") — any deviation, tightened or loosened, is legitimately
  out-of-band drift worth surfacing. The bug would be more severe in a system where "more
  restrictive than the baseline" is an intentionally allowed state that should never alarm as
  "Weakened".

## Implications for Jengo

- When reviewing (or building) any future drift/diff classifier keyed off a set/dict comparison
  (revocation reconciliation, policy diffing, permission-set auditing), check whether the
  classifier's OWN branch names imply a direction ("weakened", "downgraded", "expanded") that the
  underlying comparison (`SetEquals`, `Except`, deep-equal) doesn't actually distinguish. If a
  gained-only and a lost-only case can both hit the same branch, either split the branch by
  direction (`missing.Count>0` → weakened-ish, `added.Count>0 && missing.Count==0` → a distinct
  "tightened"/"deviated" label) or rename the branch to something direction-neutral ("changed")
  and lean on the detail text to carry the nuance.
- Not worth a CHANGES REQUESTED on its own when (a) the underlying detection is still correct
  (nothing goes unreported) and (b) the detail text already carries the accurate lost/gained
  breakdown — flag as a low-severity follow-up note in the merge comment instead, per the
  org's own proportionality convention (ORTHOGONAL-DEFERRED-DECISION / DOD-ASSERTS-PRE-EXISTING
  -PROTECTION checks).

## Connections to Existing Knowledge

- `lango-3143-network-capability-interface-only-precedent-via-program-cs.md` — the same task's
  `IAuthorizedKeysReader` interface-with-no-implementation pattern, confirmed to genuinely match
  the existing `IAuthorizedKeyInjector`/`IDatabaseGrantIssuer` precedent this PR cites.
- `<github-org>-org-gh-auth-outage-worktree-embedded-token-686.md` — same session's GH-auth recovery
  (vault entry), 10th repo confirmed.

## Actionable Takeaways

- Add "does a symmetric set/dict comparison drive a directionally-named branch?" as a quick check
  whenever reviewing a new diff/drift/audit classifier — cheap to spot (grep for `SetEquals`/
  `Except`/deep-equal feeding a branch with a directional name) and easy to miss because the
  detection itself is correct.
