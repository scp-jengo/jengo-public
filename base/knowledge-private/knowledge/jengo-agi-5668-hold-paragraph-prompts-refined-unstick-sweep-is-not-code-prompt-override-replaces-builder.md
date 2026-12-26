---
title: jengo-agi 5668 (leave a held task in its lane) refined - the "unstick sweep" is not code, a saved dashboard prompt override replaces the whole builder, the orchestrator already leaves a refused Busy to Review in Busy
source: JengoWork task 5668 BACKLOG refinement, 2026-10-16; code read on <github-org>/jengo-agi origin/develop (local clone was 8 commits behind) and <github-org>/taskmanager origin/develop
type: pattern
date_integrated: 2026-10-16
tags: [jengo-agi, agent-prompt, advance-hold, confidence-monitor, unstick-sweep, prompt-override, 4766, 4967, 5265, 5531, 5669, 5670, refinement]
relevance_to_jengo: before spec-ing or implementing any change to the todo/review/watchdog prompts, and before promising a "sweep must skip X" check. Saves a code hunt for a sweep that has no code.
---

# What the ticket asked

One shared "a confidence hold parks the task in its lane - leave it there" paragraph in the todo, review and watchdog prompts; the needs-input reminder stops naming a score gate; tests; and a check that the "unstick / watchdog sweeps" leave a busy task with advance_hold_stage alone. Mechanism and incident: [[taskmanager-4967-approved-hold-stays-stuck-approve-cannot-resume-parked-task-human-move-without-hold-accepts-nothing]].

# Findings that were not in the ticket

1. **The "Unstick-sweep" has no code.** `git grep -i unstick` on jengo-agi and taskmanager origin/develop finds only prompt prose; no scheduled task, script or skill in jengo-system-private/registry defines it. The knowledge notes (4803, 4853, 4197, 5396) show it is a manual, comment-driven run ("Unstick-sweep dd-mm (alle borden)") that puts a dead `busy` task back on `todo`. So "check the sweep leaves held tasks alone" cannot be verified in code; the spec was reworded to: record it in the PR and add a one-line skip-note to the sweep's instruction text, or file a follow-up.
2. **jengo-agi never dispatches `busy`.** Default poll statuses are BACKLOG / TODO / REVIEW (OrchestrationService); the old stale-task checker went away with the ClickUp worker (task 3073). So a held task parked in busy is safe from the poll loop; one parked in review/todo is not (5531's poll filter is not in jengo-agi origin/develop - the only `advance_hold` string there is the watchdog STEP 1.5 D prompt line).
3. **The orchestrator already owns two hops (task 4766).** `OnTaskDispatched` moves todo to busy before the agent starts; `MoveTaskToReviewOnPrAsync` moves busy to review on a reported PR and, when the server refuses, leaves the task in Busy and posts its own "[AGI PR GATE] ... move the task to Review manually" comment. So a held task can end up with the agent's summary comment AND this one, and the wording ("resolve the gate issue") fits a missing score better than a hold. Server-side C#, deliberately left out of the prompt-only ticket.
4. **A saved dashboard prompt override replaces the entire builder.** `BuildDispatchPrompt` uses `prompts.GetOverride(type)` when present, so a code-only prompt edit never reaches a type that has a saved override. Deploy checklist item for any prompt change.
5. **Shared fragments.** `BuildScoreGate422Note` is embedded through `BuildConfidenceScoreStep` (todo = "implementation", review, testing, backlog = "intent") and directly in the watchdog; a new JengoWork-only helper next to it is the natural home for a hold paragraph. The testing prompt can meet the same hold (acceptance move) but was not in the ticket.
6. Prompt cap is 400,000 chars (task 3074), so a paragraph is no size risk.

# Disposition

Refined to `refined` (not needs input): value 13 / effort 3 / urgency 8 / risk 20 / intent_confidence 78. Follow-up server tasks 5669 (approve resumes a task parked in needs input) and 5670 (human forward move accepts below-threshold scores) are still `draft` on board 3.

# Reuse

- Read origin/develop with `git show origin/develop:<path>` into a task-stamped file; a plain checkout was stale.
- When a ticket says "check the X sweep", first find out whether X is code (grep both repos) or a manual routine.
