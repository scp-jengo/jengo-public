---
title: TaskManager 5670 - quotation-backlog dispatch on a task whose code already shipped: re-quote at the human's effort, and warn that approving into planned would re-dispatch implementation
source: JengoWork task 5670 (board 3, TaskManager), TODO-labelled dispatch with transition "execute input -> quotation backlog", 2026-10-20
type: discovery
date_integrated: 2026-10-20
tags: [taskmanager, jengowork, quotation, quoted-cost, stale-quote, already-shipped, dispatch-label, human-input]
relevance_to_jengo: any dispatch at `quotation backlog` for a task that already has a merged PR and a human acceptance; any task the owner re-scores by hand and sends back through the quote lane
---

# 5670 - a re-quote request on work that is already in main

## Dispatch and trail
TODO-labelled prompt, live status `quotation backlog`; the prompt "Description" was the lane text (price it, move on), same trap as
[[taskmanager-quotation-lane-pass-how-to-quote-eur-20-per-effort-point-492-passwordmanager-startup-patches-not-ef-migrations]].
The activity log (`GET /api/items/{id}/activity`, a plain array, NOT under `/api/v2/task/`) explains the odd state:
PR #457 merged 16 Oct and acceptance set to tested_accepted 17 Oct; a human moved acceptance -> execute backlog on 20 Oct 06:56 without a
comment; the auto-retry re-fired it and a prior agent session parked it in `execute input` with a "was this on purpose?" ask;
the owner answered by ACTION, not text: effort 5 -> 3 at 07:47 (which made the EUR 100 quote stale, see
[[taskmanager-5594-triage-effort-edit-on-quoted-task-makes-quote-stale-blocks-planned-revert-restores-valid]]) and moved it to
`quotation backlog` at 07:59 with Jengo assigned. A human re-score plus a lane move IS the answer to a parked "what is missing" ask.

## What the pass did
1. Read the activity log before choosing a price (who changed effort, who moved it, in which order).
2. `PUT {"effort":3,"quoted_cost":60}` in one call: effort was already 3, so nothing changed; response showed quote v2 `valid`, 60.0 (effort x EUR 20).
3. Verified the delivered hook is still on origin/develop (`git show origin/develop:<TransitionEventService.cs> | grep AcceptBelowThresholdScoresOnHumanMoveAsync`);
   `git branch -r --contains <merge sha>` lists origin/HEAD (main) and develop.
4. Comment first, with `**What I need from you:**` as line one, then `PUT status=quotation approval` (200, no err/gate).
   implementation_confidence was NOT touched (88 from the real build stays; this pass builds nothing).

## The non-obvious part
Approving a quote into `planned` sends an agent to implement. For a task whose Done-when is already met and merged, that is a wasted
re-dispatch (or a loop). So the ask line states the shipped PR and says to approve only if NEW scope is meant, and the detail block names the two
legitimate readings: price corrected after the fact (approve, then close by hand - agents cannot move to done) or a genuinely new
increment (the confirm-dialog alternative named in the task text -> new task). Do not silently pick one.

## Tooling notes
- Duration has no field; it goes in the comment. Calibration: this build ran claim 20:13 -> merged 21:04 (about 50 min of agent time) at effort 5;
  I quoted effort 3 as about half a day to testing for a NEW increment.
- `gh pr view --repo <github-org>/taskmanager` under the default (a client-Insights) account fails loudly; `git branch -r --contains` after `git fetch` answers
  the same "is it in main" question with no token.
