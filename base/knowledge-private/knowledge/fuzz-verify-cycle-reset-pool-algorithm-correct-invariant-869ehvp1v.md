---
title: Fuzz-verifying a "no-repeat-until-pool-exhausted" algorithm requires checking the algorithm's OWN cycle boundaries, not a stricter external invariant
source: task 869ehvp1v (a client Insights, "Homepage Hero Cinema slider: avoid repeating a category/type until all have been shown"), PR #1028 review, 2026-08-14
type: pattern
date_integrated: 2026-08-14
tags: [a client-platform, code-review-technique, verification-methodology, fuzz-testing, false-positive]
relevance_to_jengo: this exact "shuffle-bag" / no-repeat-until-exhausted pattern recurs anywhere a UI rotates through a pool of items without immediate repetition (carousels, quiz question pickers, playlist shuffle, A/B creative rotation) — a naive fuzz-test invariant will falsely flag correct implementations at every cycle-reset boundary.
---

# Fuzz-verifying a cycle-reset "no premature repeat" algorithm

## Core Claim

When a diff implements a "shuffle bag" style algorithm — track a `shown` set for the
current pool, exclude shown items from candidates, and when candidates run out, **reset
the shown set and start a fresh cycle** — the correct fuzz-test invariant is: *within
each self-defined cycle (as the algorithm itself delimits it, from one reset to the
next), no item repeats.* It is NOT: *between any two occurrences of the same item, every
other pool item must appear in between.* These are different invariants, and the second
one is strictly stronger — it will produce false-positive "violations" against a
perfectly correct cycle-reset implementation, specifically right at cycle boundaries.

## Why the stricter invariant produces false positives

A cycle-reset implementation deliberately reseeds the new cycle's `shown` set with only
the **currently-displayed item** (not the full previous cycle), so that item can't
immediately repeat, but every other pool item — including ones shown near the *end* of
the previous cycle — is immediately eligible again. Example with pool `{A,B,C,D}`:
cycle 0 = `[A(seed), B, D, C]` (a full permutation, no repeat). Cycle 1 resets with seed
`C` (the last item of cycle 0) and can legally pick `B` next — even though `B` was shown
just 3 steps earlier, in cycle 0. This is correct per the actual spec ("once a pool is
fully cycled, picks can repeat from the full pool again") but fails a stricter "gap
between two same-item occurrences must contain all N-1 other items" check.

## Verified Sequence (this task)

Fuzzed `pickFeature()`'s extracted logic in isolation (2000+ random trials, pool size
3–4): my first fuzz test used the stricter gap-based invariant and immediately reported
a "violation" (`B` repeating with only `D,C` shown in between, missing `A`). Re-deriving
the invariant directly from the algorithm's own reset events (instrumenting `didReset`
and segmenting the sequence into cycles at each reset) and checking uniqueness *within
each segment* passed 5000/5000 trials with zero violations — confirming the
implementation was correct all along, and the first fuzz test's own design was wrong.

## Implications for Jengo

- When writing a throwaway fuzz-test harness to verify a rotation/no-repeat algorithm
  during code review, first write down the algorithm's *own* definition of a "cycle"
  (usually: the reset condition, e.g. "shown set reaches full pool size") and test
  uniqueness against that self-defined boundary — do not invent an independent, more
  intuitive-sounding invariant and assume it's equivalent.
- A fuzz test reporting a "violation" is itself a claim to double-check, same as any
  other automated signal — re-read the task's actual acceptance criteria (here:
  "once fully cycled, picks CAN repeat from the full pool again" was explicit in the
  Done-when checklist) before concluding the code under review is broken.
- This generalizes beyond this repo: any "shuffle bag" (avoid-immediate-repeat drawing
  without replacement, reset on exhaustion) — quiz question order, playlist shuffle,
  ad/creative rotation, A/B test bucket cycling — is vulnerable to the same
  fuzz-test-design mistake.

## Connections to Existing Knowledge

- [[headless-verify-vanilla-js-serverside-render-via-synthetic-fixture-plus-two-render-path-convention]] — same task's dual-render-owner (React + vanilla JS) verification technique; this doc covers the algorithmic fuzz-test half, that one covers the live-browser half (both were used together in this review: a live Playwright run against the real unmodified `main.js` confirmed the same no-premature-repeat + exact-retrace-on-Previous behavior end-to-end).

## Actionable Takeaway

Before trusting a fuzz test's "FAIL" on a cycle-reset/shuffle-bag algorithm, reconstruct
the invariant from the algorithm's own reset boundaries (instrument and segment by actual
reset events) rather than an intuitive-but-stricter global constraint — the two are not
equivalent, and the stricter one is very often simply wrong for this pattern.
