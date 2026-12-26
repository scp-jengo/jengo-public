---
title: A BACKLOG-status task with a complete, already-scored spec can be a cooldown-park reset, not fresh work
source: task 2998 refinement session (a client Insights, Download Dossier hero button)
type: pattern
date_integrated: 2026-09-09
tags: [orchestration, jengowork, clickup-refinement, hard-predecessor, cooldown]
relevance_to_jengo: Prevents wasted full re-refinement passes and, more importantly, prevents accidentally clobbering an already-correct spec with a worse rewrite when a BACKLOG dispatch fires on a task that isn't actually unrefined.
---

# BACKLOG dispatch on an already-refined task: cooldown reset, not a fresh ticket

## Core Claims

1. A task fetched via the BACKLOG-workflow Phase 1 GET can already have a complete
   Problem/Solution/Done-when/How-to-test/How-to-review/Technical-notes description AND
   non-null `value`/`effort`/`intent_confidence` while still sitting in `status: backlog`.
   This is not evidence the task was never refined - the standard "is it really still
   backlog" checks (orderindex, comment presence) both look clean because the LAST write
   to the task genuinely was a `backlog` PUT, made deliberately.
2. On task 2998 the comment thread showed the actual sequence: a normal refinement pass
   (comment 6764) produced the exact spec and scores seen at fetch time; a HARD PREDECESSOR
   (task 2999) was still unmerged, so the task was moved to `blocked` (comment 6814); once
   the owner asked for a status check and the predecessor's PR merged, a session posted
   comment 6891 explaining it moved the task back to `backlog` **specifically to reset the
   orchestrator's 30-day silent-exit-cooldown park**, not to invite fresh refinement - the
   comment says outright "Spec from the 06:08 refinement session still applies."
3. Treating this as a normal backlog ticket and redrafting the spec from scratch would have
   been a real regression risk: the existing spec was already correct, already scored, and
   the only thing that had changed in the interim was the codebase itself (the predecessor's
   merge shifted line numbers and removed the referenced Explore link), which a blind
   full-rewrite might not have re-verified against current code at all.

## Mechanism / Diagnostic

Before drafting anything, check for this shape:
- `value`, `effort`, AND `intent_confidence` are all already non-null at Phase 1 GET, and
  the description already matches (or nearly matches) the target Problem/Solution/Done-when
  format - this combination essentially never happens on a task that was truly never refined.
- The comment thread contains an earlier "Refined and moved to refined" comment from Jengo,
  followed by a "Blocked: hard predecessor X not merged" comment, followed (possibly after a
  human nudge) by a comment that explicitly says the predecessor is now merged and the task
  was moved back to an earlier status to clear a park/cooldown.

When this shape is confirmed, the correct action is a **light verify-and-refresh pass**, not
a full re-refinement:
1. Actually verify the named predecessor's PR is `MERGED` (`gh pr view`) and that its effect
   is really present on the default branch (`git show origin/<branch>:<file> | grep ...`) -
   don't just trust the earlier session's comment.
2. Spot-check the existing Technical notes' concrete citations (line numbers, class names,
   IDs) against the current file - a predecessor's merge commonly shifts line numbers and can
   make a previously-accurate "still live, not yet removed" caveat stale/wrong.
3. Patch only what actually drifted (checked-off predecessor bullet, corrected line numbers,
   removed now-false caveats) rather than rewriting Problem/Solution/Done-when from scratch.
4. Update `intent_confidence` honestly for THIS session's own verification work (it usually
   goes UP, since confirming the predecessor really landed removes the largest remaining
   unknown) - explain the delta in the ClickUp comment, don't silently overwrite the number.
5. Move status forward (to `refined`) and post one comment naming what was re-verified and
   what changed, so a human reading the thread understands why a "backlog" task jumped
   straight back to "refined" with no new Explore/investigation narrative.

## Why This Matters

The general LIVE-STATUS GUARD in the BACKLOG dispatch prompt is built to catch "forward
progress already happened, don't touch it" - but it's tuned for the case where progress
happened and the task moved OFF backlog. This is the inverse: progress already happened,
AND the task is back in backlog anyway, on purpose, by design of the orchestrator's own
cooldown-park mechanism. The guard's own orderindex check does not protect against this
case (orderindex is genuinely low, so the guard says "proceed") - only reading the comment
thread's narrative catches it. This is a data point for the existing "low orderindex is not
proof nothing happened" family of lessons, but with a different resolution: not "reconcile
to a later status because the old work is done," but "verify + lightly patch what's stale,
then move forward" - because a hard predecessor genuinely was outstanding at the time the
first refinement pass ran, so the spec's core content needed no rewrite, only its couple of
now-true-again/now-false-again technical facts.

## Connections

- `knowledge/backlog-livestatus-guard-low-end-blind-spot-status-collapsed-to-backlog.md` (sibling: same "trust the low orderindex less than it looks" theme, different resolution)
- `knowledge/backlog-autoblock-status-never-actuated-perpetual-redispatch-1063.md` (sibling: another case of a deliberate status reset by the orchestrator's own cooldown machinery)
