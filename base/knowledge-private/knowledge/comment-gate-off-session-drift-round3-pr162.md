---
title: A session-lifecycle-scoped gate cannot see a transition that completes entirely outside any session
source: JengoWork task 750 (jengo-agi), round 3, PR #162
type: pattern
date_integrated: 2026-09-07
tags: [jengo-agi, orchestration-service, comment-gate, state-persistence, session-boundaries]
relevance_to_jengo: Third round of the same feature (task 750). Rounds 1 and 2 fixed the anchor's TIME dimension (session-scoped vs. cross-session persisted). Round 3 fixes a different dimension entirely — the gate's OBSERVATION dimension — and the two are easy to conflate when reviewing "did we fix the session-scope bug" a second time.
---

# A session-lifecycle-scoped gate cannot see a transition that completes entirely outside any session

## Core Claims

1. `EnforceCommentGateAsync` (jengo-agi's `[COMMENT GATE]`) only ever runs from `OnWorkFinished`,
   itself only ever called after `OnWorkPickedUp` — i.e. only when jengo-agi itself dispatches an
   agent session to a task. It treats `WorkItem.Status` (read by the poller at the moment it
   decided to dispatch) as "beforeStatus".
2. `needs input`/`feedback`/`blocked` are NOT polled/dispatchable statuses (only
   `todo`/`review`/`backlog` are monitored for dispatch). So if a task leaves one of those lanes
   by any path other than the dispatched session's own actions — a human editing status directly
   via the UI/API while the task sits there, or any other out-of-band change — that transition is
   already gone from the live API by the time jengo-agi looks at the task again:
   `WorkItem.Status` already reflects the POST-drift status, and the pre-drift status left no
   trace anywhere jengo-agi can see (no status-history API exists on either ClickUp or JengoWork).
3. Round 1 and round 2 of this exact feature both fixed a DIFFERENT dimension of the same gate:
   whether the anchor for "has a comment landed since X" survives across multiple SESSIONS
   (session-scoped snapshot → persisted per-task entry). Round 3's bug survives even a perfectly
   correct persisted anchor, because the anchor is never even CONSULTED for a transition no
   session ever witnessed start-to-finish.
4. The fix: compare the freshly observed status at `OnWorkPickedUp` against the last status
   jengo-agi actually PERSISTED for that task, before overwriting the session's own pickup
   anchor. A mismatch means the task drifted with no session in between; gate-check that drift
   using the exact same anchor/fail-open logic as a session-witnessed exit (trivially reusing
   `ResolveCommentGateAnchorMs`/`HasCommentSinceAnchor`, since the tracked status IS the
   "beforeStatus" by construction in this path).

## Architecture / Mechanism

`EnforceCommentGateDriftAsync(work)`, called from `OnWorkPickedUp` before `_sessionPickupAtMs` is
recorded: `_commentGateStatusSince.TryGetValue(key, out tracked)` → if `tracked.Status !=
work.Status`, the task drifted since jengo-agi last observed it. Anchor = `tracked.SinceMs`
(always, since `tracked.Status` matches "beforeStatus" by construction). Shared
`CheckAndRecordCommentGateTransitionAsync` runs the same check/fire/record body for both this
path and the original session-end path (`EnforceCommentGateAsync`), so both stay identical.

**Disclosed residual gap (still open after round 3):** a task whose ENTIRE visit to a gated lane
— entering AND leaving it — happens between two jengo-agi observations, with no session ever
dispatched anywhere in between, still has no prior tracked entry to diff against. A genuinely
brand-new task created directly in a gated lane and moved out before jengo-agi ever sees it is
still invisible. Closing that needs either (a) a status-history API on the source system (none
exists), or (b) a periodic ambient sweep of the four gated lanes across every monitored project
(real added ClickUp/JengoWork API and rate-limit cost — this project already has documented
429-storm incidents from stacking periodic per-status fetches). Left as a follow-up call, not
implemented in PR #162.

## Implications for Jengo

- When a gate/rule is implemented as a hook on a dispatch lifecycle (`OnWorkPickedUp`/
  `OnWorkFinished`), ask a SEPARATE question from "does the anchor survive across sessions"
  (rounds 1-2's question): "can the thing this gate is supposed to catch happen when NO session
  is ever dispatched for it at all?" If the monitored/pollable status set is a strict subset of
  the full status space (true here: needs input/feedback/blocked are unpollable), the answer is
  yes, and the dispatch-lifecycle hook alone is structurally blind to it.
- The fix pattern (compare freshly-observed state against the last PERSISTED observation, at the
  EARLIEST point a session touches the entity again) generalizes to any jengo-agi gate built the
  same way: a persisted "last known state" comparison at pickup time retroactively covers drift
  the dispatch loop's own polling never directly witnessed, as long as SOME later session
  eventually touches the entity again.
- Three rounds of the same task, three different genuine bugs, none of which the prior round's
  review caught even with unit tests passing 100%: this is not evidence of sloppy review — the
  three bugs are on three genuinely orthogonal axes (session-scope, lane-to-lane anchor reuse,
  observation-only-via-dispatch) that don't share a test surface. When reviewing a "gate that
  fires a fallback comment/reverts a silent transition" feature, explicitly enumerate the axes
  (WHEN is the anchor set, WHERE does the anchor persist, HOW does the system ever get a chance
  to check) rather than re-testing the same scenario more thoroughly.

## Connections to Existing Knowledge

- Direct continuation of [[jengo-agi-session-scoped-gate-anchor-must-persist-across-sessions-750]]
  (round 1→2: anchor must persist across sessions) and
  [[comment-gate-lane-to-lane-persisted-anchor-gap-750-pr147]] (round 2 review: persisted anchor
  doesn't guarantee the covering comment is ABOUT the right transition). This finding is a THIRD,
  independent axis: the anchor can be perfectly correct and still never get consulted at all.
- Same family as [[jengoagi-no-comment-enforcement-any-status-task750]] (the original task-476
  refinement finding that no comment-existence check existed for any status change) — round 3's
  residual gap (brand-new task, never tracked) is the modern descendant of that same "some paths
  bypass the check entirely" problem, now narrowed from "any status change" to "a status change
  jengo-agi never has a session for."

## Actionable Takeaways

- For any future "does X happen" gate keyed off `OnWorkPickedUp`/`OnWorkFinished`: explicitly
  check whether the full status/state space the gate cares about is a superset of the
  polled/dispatchable status space. If so, add the symmetric "check for drift since last
  observation" step at pickup time — don't assume the session-end check alone covers exits from
  every gated state, since exits that happen with no session running are invisible to it.
- When a task has bounced 2+ rounds on the "same" bug, verify it's actually the same axis before
  re-patching the same code path more thoroughly — re-read the failure report for a NEW verb
  ("moved out of" vs. round 2's "since it was last moved to") that might signal a genuinely
  different, adjacent gap rather than the same one recurring.
