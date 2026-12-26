---
title: Watchdog's Step 4.5 concurrent-session guard can be silently defeated by an unsorted "last comment" read
source: watchdog session, task 869ekcbwf (a client Insights, partial historic dates), 2026-08-19
type: pattern
date_integrated: 2026-08-19
tags: [watchdog, clickup, concurrent-session, process-discipline, false-negative]
relevance_to_jengo: a documented safety guard was followed literally but executed sloppily, producing the exact outcome it exists to prevent
---

# Step 4.5's guard exists, was invoked, and still failed — because "check the latest comment" is ambiguous

## Core Claims

1. Watchdog's STEP 4.5 protocol requires re-fetching ClickUp comments immediately before
   posting/merging, specifically to catch a concurrent session's verdict that landed mid-session.
   On task 869ekcbwf this session DID re-fetch, DID notice the comment count had grown (5 → 6),
   and still merged PR #1128 over a genuine, still-applicable CHANGES REQUESTED review posted
   2 minutes before the merge.
2. Root cause: the re-fetch was read via `$comments.comments | Select-Object -Last 1` with no
   explicit sort. ClickUp's `/comment` endpoint returned newest-first in this call; `-Last 1`
   on that unsorted array landed on the OLDEST comment (the original "PR opened" comment from
   over an hour earlier), not the new one. The session concluded "no new activity, same as
   before" from content that was, by coincidence, plausible-looking as a non-event.
3. The actual new comment was substantive: a full independent re-review of the exact commit
   about to be merged (`headRefOid` matched), finding the merged-worthy parts genuinely fixed
   but flagging one real remaining gap central to the task's own acceptance criteria (see
   [[precision-picker-entry-widget-not-precision-aware-869ekcbwf]] / the sibling insights.jsonl
   entry on this same task). The watchdog's own numeric check (5 vs 6) had already surfaced the
   discrepancy; only the content-level misread let it slip through.
4. The mistake was caught only via an unrelated cross-check minutes later — a `worktrees.pool.md`
   entry left by the concurrent review session described a different outcome ("verdict CHANGES
   REQUESTED, task → todo") than what the watchdog had just posted ("merged, moving to
   testing"). Without that lucky second signal, the false "testing" status would have stood
   uncorrected.

## Key Relations

- Distinct from the 869edf3na occurrence already documented in `AgentCoordinator.cs`'s STEP 4.5
  text: there, the STEP-1 fetch itself was stale (old count carried forward, never re-checked at
  all). Here, the re-check *happened* and *did* detect a count change — the failure was one level
  deeper, in how the new comment was read once a change was already known.
- Same family as [[stale-comment-claiming-shared-content-locates-missing-wiring]] and other
  "the safeguard exists in the instructions but requires exact execution to actually work"
  patterns — a documented rule is not self-enforcing; an agent can satisfy its letter (re-fetch
  happened, count was checked) while violating its spirit (the new content was never actually
  read) if the read step itself has an unstated assumption (sort order).
- [[jengoagi-orchestrator-requeues-already-shipped-tasks]] and the loop-threshold family are
  about *why* watchdog fires; this is about a failure mode *within* a watchdog fire that can
  ship a wrong status even when the diagnostic process is otherwise sound.

## Implications for Jengo

- Fixed at the source: `AgentCoordinator.cs`'s `BuildWatchdogPrompt` STEP 4.5 now requires (a)
  recording the STEP 1 comment count as an explicit number, (b) sorting the re-fetch by `date`
  ascending before reading anything, (c) an explicit numeric diff against the recorded count,
  and (d) reading every comment at or past the old count in full — not glancing at "the latest
  comment" as an undifferentiated single item.
- General lesson beyond this one prompt: any instruction that says "check if X is unchanged"
  without specifying HOW to determine X (sort order, exact index, explicit count) invites an
  agent to satisfy it with the cheapest read that superficially looks like compliance. When
  writing or reviewing a guard/gate instruction, prefer a mechanical, order-independent
  comparison (a count, a hash, a max-timestamp) over a natural-language description of "the
  latest one" that depends on an unstated API ordering guarantee.
- API response ordering should never be assumed. ClickUp's `/task/{id}/comment` endpoint order
  was newest-first in this call; other endpoints/pagination states could differ. Any script or
  prompt instruction that reads "the last item" from a fetched list must sort by the relevant
  timestamp field first, every time, rather than trusting positional order.

## Actionable Takeaways

- When re-implementing or auditing any "recheck before acting" guard (not just ClickUp
  watchdogs — this generalizes to any polling/recheck step against an API with unspecified
  ordering), require an explicit sort + explicit count diff, not a positional "last" read.
- If a watchdog catches itself in this exact mistake mid-session (a status/comment already
  posted, then contradicted by cross-checking another source), the correct recovery is: post
  one correction comment explaining what happened plainly, revert the status to what the
  missed review actually asked for, and leave the task in a state the next session can pick up
  cleanly (here: a rewritten task description narrowing scope to exactly the still-open gap)
  — not silence, and not a second attempt to quietly paper over the first mistake.
