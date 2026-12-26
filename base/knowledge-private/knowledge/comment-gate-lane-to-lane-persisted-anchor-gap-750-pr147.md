---
title: Persisted "lane entry" gate anchors don't distinguish which lane a stale comment actually explains
source: JengoWork task 750 (jengo-agi), PR #147 round-2 review
type: pattern
date_integrated: 2026-09-04
tags: [jengo-agi, orchestration-service, comment-gate, state-persistence, review-technique]
relevance_to_jengo: jengo-agi's [COMMENT GATE] (task 750) is the second gate (after [EVIDENCE GATE]) built on a persisted per-task anchor rather than a session-scoped snapshot. Round 2's design (see [[jengo-agi-session-scoped-gate-anchor-must-persist-across-sessions-750]]) fixed the session-scoped false positive, but the fix's own anchor-resolution rule has a narrower, disclosed edge case worth naming for any future gate built the same way.
---

# Persisted "lane entry" gate anchors don't distinguish which lane a stale comment actually explains

## Core Claims

1. PR #147 anchors a "was this explained" check on `{Status, SinceMs}` — the CURRENT (before-)status and when the task entered it — not on which specific comment content addressed that status. This correctly fixes round 1's session-scoped false positive (an old, real explanation for the current lane no longer re-triggers a fallback), but it does not require the covering comment to be ABOUT the transition being checked.
2. For a lane-to-lane move (e.g. `needs input` → `blocked`), the anchor is the OLD lane's entry time (`needs input`'s `SinceMs`). Any comment posted after that — including one that only explained entering `needs input`, weeks earlier, with zero mention of `blocked` — satisfies the check. The transition into `blocked` itself can be completely silent and the gate will not fire.
3. This is a narrower failure than the original task-476 bug (zero comments ever): here a comment exists, it's just stale and about a different lane. It was explicitly disclosed by the implementer as an unconfirmed judgment call (PR comment, `implementation_confidence` note) rather than found by review — the review's job was to independently assess whether it's acceptable, not just detect it.
4. The judgment call is a defensible reading of the literal instruction ("at least one comment since it was last moved to the needs input/feedback/review/blocked state") — the instruction describes checking against the state being LEFT, not requiring a fresh comment for the state being ENTERED. Given that, and that the task's own two documented test scenarios don't cover lane-to-lane moves, this was approved-with-a-flag rather than sent back as CHANGES REQUESTED.

## Architecture / Mechanism

`ResolveCommentGateAnchorMs(beforeStatus, sessionPickupAtMs, trackedBeforeStatusEntry)`: if `beforeStatus` is itself a gated lane AND the persisted entry's `Status` matches `beforeStatus`, anchor = the persisted `SinceMs`. Otherwise anchor = this session's pickup time. `HasCommentSinceAnchor` then checks ANY comment (any content, any purpose) postdates that anchor — it has no concept of "is this comment actually about this transition."

The design also self-heals staleness safely: if a human moves a task status manually outside a session, the persisted entry goes stale (still shows the old status), and the next session's `beforeStatus` (read live) won't match it — `ResolveCommentGateAnchorMs`'s equality check catches this and falls back to session pickup time rather than using a mismatched, unrelated anchor. That defensive check is good design; it just doesn't extend to the lane-to-lane case because the persisted entry legitimately *does* match `beforeStatus` there — the mismatch is topical, not statusal.

## Implications for Jengo

- When building or reviewing a persisted "since when has X been true" gate anchor, ask separately: (a) does the anchor correctly span multiple sessions (round 1→2's question), and (b) does satisfying the anchor's TIMING requirement also guarantee the covering evidence is about the right THING (this finding's question). These are independent axes — a design can get (a) right while still being loose on (b).
- Tightening (b) here would mean: a lane-to-lane move re-anchors on the session's own pickup time (never reuses the old lane's persisted entry), requiring a fresh comment for every lane-to-lane hop. Left as a named follow-up, not implemented — the owner's call.
- Verification technique worth reusing: independently rebuilding a PR's own claimed test/build numbers against a fresh `origin/develop` worktree (not just re-running the PR's own suite) caught a minor inaccuracy in this PR's stated verification ("11 new tests" vs. an actual 9, `develop` baseline 53 → PR 62) — a cheap, mechanical way to sanity-check any "N new tests" claim without re-deriving intent.

## Connections to Existing Knowledge

- Direct continuation of [[jengo-agi-session-scoped-gate-anchor-must-persist-across-sessions-750]] (round 1→2 fix) — same feature, this is the round-2 review's own finding on top of that fix.
- Same family as the review checklist's PRE-MERGE DESIGN-CONFIRMATION GATE / ORTHOGONAL-DEFERRED-DECISION patterns (`jengo-system-private` review protocol): a disclosed, defensible interpretation gap that doesn't block merge but deserves an explicit named follow-up rather than silent approval or a bounce.
- Round 3 ([[comment-gate-off-session-drift-round3-pr162]]) found a THIRD, independent axis on the same gate: this doc's lane-to-lane gap and round 1→2's cross-session anchor gap both assume a session eventually witnesses the transition; round 3's bug is that a transition can happen with no session involved at all, since needs input/feedback/blocked aren't polled/dispatchable statuses.

## Actionable Takeaways

- When reviewing ANY gate anchored on "time since state X was entered," explicitly test the lane-to-lane (or state-to-state) case separately from the simple lane-exit case — they can have different correctness properties even when the code path looks unified.
- Re-derive a PR's claimed test-count delta against a fresh checkout of the PR's actual base branch before repeating it in a review comment; a live JSON round-trip smoke test of any new persisted-record type is cheap (a throwaway 20-line console project) and catches a real serialization gap the PR's own unit tests may not cover if they only exercise pure logic, not the actual Save/Load I/O.
