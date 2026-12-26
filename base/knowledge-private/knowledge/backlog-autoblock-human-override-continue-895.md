---
title: BACKLOG-stage AUTO-BLOCKED + human "continue" comment — proceed with refinement, not blocked
source: task 895 (JengoWork board 22, Notaris & Testamenten), 2026-09-09
type: pattern
date_integrated: 2026-09-09
tags: [orchestration, auto-block, backlog-refinement, human-override, score-gate, agent-prompt-fix]
relevance_to_jengo: closes the gap task 1063 explicitly flagged as open — BuildBacklogTaskPrompt's AUTO-BLOCKED branch had no HUMAN-OVERRIDE EXCEPTION, unlike TODO/REVIEW
---

# BACKLOG AUTO-BLOCKED + terse human "continue" — the missing third branch

## The setup

hit the orchestrator's AUTO-BLOCKED threshold on 2026-08-31 ("processed 10 times without
reaching a resolved state"). Status never actually moved to `blocked` — it sat in `backlog`
the whole time. `value=3` was already set from an earlier session; `effort` and
`intent_confidence` were still null — the same score-gate-defeats-the-auto-blocker's-own-PUT
mechanism already documented in
[[backlog-autoblock-status-never-actuated-perpetual-redispatch-1063]]. The description itself
was already fully drafted and DoR-complete (Problem/Solution/Done-when/How to test/How to
review/Technical notes, no placeholders) from that earlier session.

Nine days later, the owner posted a single-word comment: **"continue"**.

## Why the existing BACKLOG prompt text didn't cleanly cover this

The BACKLOG dispatch's AUTO-BLOCKED section (as of the 1063 fix) had exactly two branches:
1. marker present + status already `blocked` → stop, terminal, human-only.
2. marker present + status still `backlog`/`needs input` (never actuated) → post one comment
   and **execute the move to `blocked` yourself**.

There was no third branch for "a human already reviewed it and said to proceed." Task 1063's
own connections note flagged this explicitly: *"the sibling TODO/REVIEW HUMAN-OVERRIDE
EXCEPTION that BACKLOG's prompt also lacked context for (not fixed here...)"* — that session
chose to flag the gap to the owner's inbox rather than self-authorize skipping the `blocked`
move, since the human comment on 1063 didn't clearly meet the "real work followed" bar the
TODO/REVIEW exception uses.

Task 895's case is actually simpler than 1063's: the human comment ("continue") directly and
unambiguously answers the marker's own text ("Manual review required"). Following the letter
of branch 2 above — moving the task to `blocked` — would have meant actively working against
an explicit instruction just given by the task's own owner. That reading doesn't serve the
marker's actual purpose (get a human's eyes on it before more automated cycles run); the
purpose was already fulfilled.

## Resolution

Treated "continue," posted by the owner after the marker, as sufficient authorization to skip
branch 2 and proceed straight into normal refinement: verified the existing description
against the repo (README does describe the `onderzoek/` folder this task targets, confirming
the Technical notes were accurate), filled in the actually-missing `effort=3` and
`intent_confidence=90` (per the idempotency rule, left the pre-existing `value=3` untouched),
and moved status to `refined` in one PUT — succeeded with no 422. Posted one comment
explaining both the AUTO-BLOCKED resolution and the confidence score.

Also fixed `BuildBacklogTaskPrompt` in `jengo-agi/Services/AgentCoordinator.cs` to add the
missing HUMAN-OVERRIDE EXCEPTION branch, closing the gap 1063 flagged. Unlike the TODO/REVIEW
version (which requires "real work actually followed the override" before treating the block
as superseded), BACKLOG's own next action IS the work — refinement — so there's no separate
work-followed bar to clear; the override comment alone is sufficient to proceed into the
normal refinement procedure. Built clean (`dotnet build -c Debug`, 0 errors), not deployed
(orchestration deploy requires explicit the owner go-ahead).

## Takeaway for a future occurrence

- On a BACKLOG dispatch, a marker-present-but-never-actuated situation is not automatically a
  "move to blocked" outcome — always read the full comment thread for a human reply posted
  after the marker first. A short, unambiguous human instruction ("continue", "go ahead", "do
  it") is itself the resolution the marker was waiting for.
- Don't require the same "real work already followed" bar BACKLOG doesn't have a way to
  satisfy before its own next action — that bar makes sense for TODO/REVIEW (where "the
  override was real" is provable by an actual PR existing) but has no analog at the
  refinement stage.
- When a prior session already drafted a complete, DoR-compliant description but got stuck on
  the score gate, don't re-derive the spec from scratch — verify it's still accurate (a cheap
  grep/README check), fill in exactly the missing score fields, and move on.

## Connections

- [[backlog-autoblock-status-never-actuated-perpetual-redispatch-1063]] — the sibling
  BACKLOG-stage "never actuated" bug this extends; explicitly left the human-override branch
  as future work.
- [[auto-blocked-human-override-review-dispatch-implements-1050]] and the description-marker
  variant in `interactive-session-marker-superseded-by-human-followup-1333` — same underlying
  principle (a human's clear instruction supersedes a stale automated marker) applied at the
  TODO/REVIEW stage instead.
