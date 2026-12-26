---
title: Jengo AGI 5735 (tester prompt hands low-confidence passes to acceptance) - the ask collides with Rule 3 and with the server's advance hold; only "move first, write the score after" works
source: JengoWork task 5735 (BACKLOG refinement), taskmanager branch feature/5443-testing-lane-full-automation (PR #477, unmerged), 2026-10-17
type: pattern
date_integrated: 2026-10-17
tags: [jengo-agi, testing-lane, 5735, 5443, 5024, 5599, 5265, advance-hold, rule-3, acceptance, tester-prompt, needs-input]
relevance_to_jengo: any change that lets an agent enter acceptance below the 80 threshold; any prompt that tells an agent to write a confidence score and then move a task; any ticket that cites an endpoint as "done" without a merge check.
---

# The case

Follow-up of 5443: `BuildTestingTaskPrompt` still has outcome (C) "tests passed but confidence is low -> stay in testing", which leaves a task waiting for a person INSIDE testing. The ticket asks for: low-confidence pass -> acceptance with a LOW test_confidence, report pass/fail/flaky to `POST /api/items/{id}/testing/outcome`, follow `next`, keep the 5024 rule (never human acceptance, never done). Refined to a spec, then parked in `needs input` with an A/B/C proposal.

# What the ticket did not say

1. **A second parking outcome sits in the same prompt.** STEP 2 ("no How to test section -> post a comment, DO NOT change the status, leaving in testing for human review") also leaves a person waiting inside testing. Done-when #1 ("no outcome that leaves a task waiting for a person") is not met by fixing only outcome C. Spec routes it through the same low-score hand-over.
2. **Zero-tolerance Rule 3 forbids the ask as written.** rules/zero-tolerance.md (updated by the owner 2026-10-09): agents may enter acceptance only when ALL four confidence scores are >= 80, otherwise the maximum is testing. The tester session loads that rule, so a prompt saying "move to acceptance with a LOW score" would contradict it in the same session - the exact two-rule-sets problem the 5024 review caught ([[review-lane-default-instructions-contradict-injected-tester-prompt-cross-repo-5024]]). A zero-tolerance rule is the owner's to amend, so the refinement asks (A/B/C) instead of deciding.
3. **The server enforces an order.** `ConfidenceStages.CheckAdvanceHold`: an agent writing a below-threshold score while the task sits in the score's own stage parks the task on an advance hold, and agents are then refused forward moves with 403 ([[taskmanager-advance-hold-5265-403s-agent-forward-move-review-loops-until-human-clears-watchdog-4454]]). So "write test_confidence=40, then PUT acceptance" strands the task in testing - the very state the ticket wants gone. The order that works: move to acceptance FIRST (acceptance is not a scored stage, `StageOfLane(acceptance)` is null, so a later score write sets no hold), then overwrite the score. Task 5599 fills a null test_confidence with the threshold on acceptance entry, so the overwrite is mandatory or the "low" score silently becomes 80.
4. **The endpoint is not merged.** `/api/items/{id}/testing/outcome` exists only on taskmanager branch feature/5443-testing-lane-full-automation; deployed b7959c7 predates it and a live POST to a non-existent item returns 405 (SPA fallback signature) rather than 404. PR #477 merged + deployed is a hard predecessor, not a question for the owner. The endpoint only RECORDS and answers; the tester still makes the lane move itself.
5. **An existing test pins the old wording.** `OnePassGuard_BuildTestingTaskPrompt_PathC_ContainsRedispatchWarning` (TestingLaneDispatchTests.cs) asserts "re-dispatch" and "below the board threshold"; the one-pass guard (low test_confidence stops re-dispatch) is moot once the task leaves testing, so the test needs rewriting, not just extending.

# Decision proposal posted (task comment 27336)

A prompt-only + Rule 3 one-line exception (effort 3, recommended); B = A + taskmanager change so the hand-over does not depend on the order (effort 8, two repos); C = keep Rule 3, ship only the classified reporting (contradicts 5443). Scores: value 8, effort 3, urgency 5, risk 35, intent_confidence 65.

# Actionable takeaways

- Before specing "agent does X then Y with a score", read the server's score->stage->hold mapping; the order of a score write and a lane move can decide whether the move is allowed.
- A ticket that says "server side is done" needs a merge check on the cited PR (`git grep` the route on origin/develop) - here it was not merged.
- When a prompt change reverses a stated zero-tolerance rule for one role, the rule text and the prompt must be changed together or the session sees two contradicting instructions; that is a the owner decision, so refine fully and ask once with a recommendation.
- The 720 KB refinement skill cannot be Read whole: grep headings and read slices. `gh pr view` on <github-org>/taskmanager failed (GraphQL could not resolve the repo with the ambient token); git fetch on the local clone gave the answer instead.
