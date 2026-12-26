---
title: Session-scoped gate-state anchors break when the check semantically spans multiple sessions
source: JengoWork task 750 (jengo-agi), round 2 — the owner's testing-failed comment #4306
type: pattern
date_integrated: 2026-09-04
tags: [jengo-agi, orchestration-service, comment-gate, state-persistence, session-boundaries]
relevance_to_jengo: jengo-agi's OrchestrationService has several "gate" mechanisms (EVIDENCE GATE, COMMENT GATE, status-rule enforcement) that all snapshot something at OnWorkPickedUp and diff it at OnWorkFinished. This pattern is correct only when the invariant being checked is genuinely scoped to one session — it silently breaks the moment the real-world invariant spans however many sessions a task sits untouched.
---

# Session-scoped gate-state anchors break when the check semantically spans multiple sessions

## Core Claims

1. A background orchestrator that snapshots state at "work picked up" and diffs it at "work finished" is a natural, simple pattern for detecting "did X happen during this session" — but it silently produces the wrong answer whenever the real requirement is "has X happened since some earlier, cross-session event", not "since this session started".
2. The failure mode has two directions, not one: a session-scoped anchor can both (a) miss a genuine violation (an unrelated comment posted early in the same session satisfies a diff check even though it isn't the real explanation) and (b) produce a false positive (a later session that merely OBSERVES an already-explained state re-triggers the check because the real explanation predates that session's own snapshot).
3. The fix is not "check harder within the session" — it's recognizing the anchor itself needs to be a property of the STATE (e.g. "since the task entered lane X"), not a property of the SESSION, and persisting it accordingly (surviving restarts, spanning however many sessions).
4. A safe anchor timestamp for "this session caused a transition into status Y" is the session's PICKUP time, not its FINISH time — using finish time creates a self-race where an explanation comment posted moments earlier in the very same session reads as "before the anchor" and fails the check that exists specifically to detect its absence.

## Key Concepts

- **Session-scoped snapshot/diff**: capture a count or state at pickup, compare a fresh read at finish. Correct ONLY when "did it change during this exact session" is the actual question.
- **Cross-session persisted anchor**: a small `{status, sinceMs}` record per task, written to disk, that survives restarts and answers "since when has this task been in status X" regardless of how many sessions have touched it since.
- **Self-race**: using "now" (finish time) as the anchor for a transition this exact session just caused, when a legitimate explanation was posted moments earlier in that same session — the anchor ends up LATER than the comment meant to satisfy it.

## Architecture / Mechanism

jengo-agi's `[COMMENT GATE]` (task 750) requires a comment before/after a task enters or leaves one of 4 "explanation lanes" (needs input, feedback, review, blocked). Round 1 (PR #135) implemented this as: snapshot comment COUNT at `OnWorkPickedUp`, diff against a fresh count at `OnWorkFinished`. This is architecturally identical to the sibling `[EVIDENCE GATE]`'s pattern and passed both of the task's own literal test scenarios — but the owner's live testing found it insufficient: "the gate must not check if the task has comments but if the task has at least one comment since it was last moved to the [lane] state."

The concrete bug this reframing fixes: a task can sit in a lane (e.g. `review`) across many dispatch sessions with a perfectly good explanation comment posted back when it entered. A LATER session that finally leaves the lane, with no new comment of its own, would incorrectly re-fire the fallback under the session-scoped design — the real explanation predates that later session's own snapshot, so the diff sees "0 new comments" even though the lane is genuinely well-explained.

Round 2's fix: persist `{Status, SinceMs}` per task (`comment-gate-status.json`, survives restarts). When leaving a TRACKED lane, anchor on the persisted `SinceMs` (however old). When freshly entering a lane this session (no relevant tracked history), anchor on this session's own PICKUP time — not finish time, to avoid the self-race described above. Extracted the anchor math (`ResolveCommentGateAnchorMs`) and comparison (`HasCommentSinceAnchor`) as pure static methods so the exact regression is unit-testable without HTTP mocking (this project has none).

## Implications for Jengo

- Before shipping ANY gate/rule mechanism keyed off "did X happen during this session" (matching the `OnWorkPickedUp`/`OnWorkFinished` pattern in `OrchestrationService.cs`), ask explicitly: is the real-world invariant genuinely scoped to one session, or can the relevant state legitimately span multiple sessions (a task sitting in a status for days/weeks across many dispatch cycles)? If the latter, the anchor must be persisted per-entity, not per-session.
- When persisting a "since when did X become true" anchor, and a session's OWN action causes X to become true, anchor on that session's PICKUP time, not its finish time — anything the session itself produces (a comment, a file) as evidence for the transition happens strictly after pickup, so pickup is a safe conservative lower bound that avoids self-racing against the session's own explanation.
- `EnforcePostSessionStatusRulesAsync`/`EnforceCommentGateAsync` and any future sibling gate are exactly the place to apply this check before adding new session-scoped state.

## Connections to Existing Knowledge

- Sibling to the existing `[EVIDENCE GATE]` fail-open convention (`HasAttachmentAsync` failing open toward `true`) — same file, same author intent, worth re-auditing for the identical session-vs-entity-scope question if it's ever extended to check "evidence since entering review" rather than "evidence this session".
- `RateLimitAutoProbeSchedulerService`'s and `IsCommentGateRequired`'s own test conventions (pure static methods, no HTTP mocking) are the established pattern for testing this class of orchestrator logic in jengo-agi, which has no HTTP-mock scaffolding.
- Round 3 ([[comment-gate-off-session-drift-round3-pr162]]) is this pattern's own cautionary sequel: fixing the cross-session anchor (this doc) does not fix a transition that happens with NO session at all — a genuinely separate axis this doc's "spans multiple sessions" framing didn't anticipate, since it still implicitly assumed some session eventually witnesses every transition.

## Actionable Takeaways

- When reviewing or extending any `OnWorkPickedUp`/`OnWorkFinished`-keyed state in `OrchestrationService.cs`, explicitly check whether the underlying invariant can span multiple sessions. If so, it needs a persisted (disk-backed, restart-surviving) per-entity anchor, not an in-memory per-session snapshot.
- Extract anchor-resolution and comparison logic into pure static/internal methods early, even before a review flags the gap — this project's convention (and its total absence of HTTP mocking) makes pure-logic extraction the only realistic way to unit-test this class of fix.
