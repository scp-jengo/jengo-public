---
title: "Experiment 2026-09-07-board1-sibling-precedent-grep: verdict worked - knowledge grep comes first, no cold Explore (task 5752)"
source: JengoWork task 5752 (experiment-gate, backlog dispatch), 2026-10-18
type: pattern
date_integrated: 2026-10-18
tags: [experiment-gate, verdict-worked, clickup-refinement, board-1, knowledge-grep, transcript-scan]
relevance_to_jengo: a skill rule can be judged from retained transcripts by tool-call ORDER, not by whether the rule text was quoted; also shows how little of a 720 KB skill file a session actually sees.
---

# Experiment 2026-09-07-board1-sibling-precedent-grep: verdict `worked`

**Proposal:** `events/session.jsonl:573` (task 1791, commit `58b235f`): the board-1 row of
`skills/clickup-refinement.md` tells refinement sessions to grep `jengo-knowledge-private/knowledge/` for the
ticket's behavior noun BEFORE Explore-delegating into `AgentCoordinator.cs` / `OrchestrationService.cs` cold.
Expected effect: shipped sibling features are caught faster and the right extension point is cited.

## What the transcripts show

Scan of 102 retained Jengo AGI backlog-refinement transcripts (2026-09-23..10-18; Claude transcripts keep ~30 days,
so nothing before 09-17 exists). Per transcript: index of the first topical knowledge-base search (Grep with the
knowledge path, or `ls | grep` / `grep` on `knowledge/`, minus housekeeping such as insights/reflection/git calls),
index of the first description PUT, and every `Agent`/`Task` call.

- 2026-10-05..10-17: 47 sessions, 40 reached a description PUT, 32 of those (80%) ran a topical knowledge-base
  search before that PUT. Zero `Agent`/Explore calls in all 47.
- 2026-09-23..10-04: 54 transcripts (many are ~21-line stubs with no tool work), 15 with a topical
  search, 2 Explore calls: task 4008 (09-23, right after the rule text was read) and task 4284 (09-25). Both
  Explored cold before any knowledge grep. These are the only counter-examples.
- Siblings caught before the description was written: 5690 (grep `8199`/`redeploy` led to the self-deploy note, so
  the "redeploy by hand" premise was stale; shipped in 5542), 5497 (grep `plugin-check|5144` led to the 5144
  WordPress.org plugin-check note it extends), 5704 (read the 5690 and version-tracked notes before speccing).

## Caveats (why the verdict line says "partial attribution")

1. No baseline: transcripts start after the proposal, so the pre-experiment rate is unknown.
2. Exposure is low: only 16 of 102 transcripts ever show the rule text (`behavior noun FIRST`). The skill file is
   ~720 KB, so `Read` fails above ~60 lines and sessions grep for headings instead. Most sessions grepped the
   knowledge base anyway, from the dispatch prompt's KNOWN PROJECT CONTEXT list and general habit.
3. The metric counts a search that happens, not a search that was decisive; the three examples above were checked by
   tool-call order and the notes each session read, the rest were not examined.

## Why `worked` and not `unknown`

The expected effect is the behaviour plus a concrete catch. Both happened repeatedly, and the only cold Explores
are the earliest two sessions. Whether the rule or the surrounding prompts caused it cannot be separated, but the
rule costs one sentence and the outcome is what was asked for.

## Closing a verdict task (reuse)

- `testing` is unreachable: the gate asks for `review_confidence`, then `completion_evidence: merged_pr`, and a
  gate task has no PR. `feedback` works after a comment that leads with `**What I need from you:** Please close this
  task ...` (the `input_summary` gate); the sibling verdict tasks 5765/5766/5770/5771/5773 ended the same way.
- Scores used for these tasks: value 2-3, effort 1, urgency 1, risk 2-3, intent_confidence ~80.
- Push via a scratch clone and re-apply in a fetch/reset loop; the shared knowledge clone is dirty and behind.

## Connections

`experiment-gate-named-predecessor-id-check-verdict-unknown-fetch-seen-avoided-roundtrip-unobservable-5771.md`
(same scan method, verdict unknown), `experiment-gate-orchestration-patterns-skill-verdict-unknown-no-read-seen-no-handoff-need-baseline-5766.md`,
`jengo-agi-batch-mixed-status-1791-extends-1522-same-lane.md` (the case that produced the rule).
