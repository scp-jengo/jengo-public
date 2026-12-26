---
title: A detector tuned on the ticket's paraphrase of an error misses the server's real wording - the capability-gap classifier would have filed nothing for the incident it was built for (task 4086, PR #280)
source: JengoWork task 4086 (board 1, jengo-agi, REVIEW), 2026-10-17
type: pattern
date_integrated: 2026-10-17
tags: [jengo-agi, capability-gaps, classifier, error-text, review, taskmanager, score-gate, intent_confidence]
relevance_to_jengo: before approving any handler that decides from error TEXT (classifier, retry rule, auto-filer), read the owning server's source for the literal message and run it through the detector; a test fixture copied from the ticket proves only that the paraphrase matches
---

# Classifier tuned on a paraphrase

## What happened

- Task 4086 builds a handler that turns a failed MCP tool call into one deduplicated JengoWork backlog task. Its motivating case (a team member, tasks 4420/4421): `create_task` has no `intent_confidence` field, so creating into `planned` is rejected.
- PR #280 classified errors by regex. Its fixture for the motivating case was the sentence from a team member's comment: `INVALID_ARGUMENT: workflow score gate requires intent_confidence`. All 91 new tests were green, including create-then-enrich and 403-creates-nothing.
- TaskManager never says that. `TaskManager.Api/Services/VerifyGateService.cs` answers `value, effort and intent_confidence must be set to create a task past backlog/needs input (missing: intent_confidence)`, and the 422 body is `{"gate":"scores","missing":["intent_confidence"],"taskId":..,"reason":".."}`. A throwaway probe through the PR's classifier returned NotAGap for every one of those shapes (and for the review and testing gates), so the incident behind the task would have produced no task at all.
- Fix made in review (commit 8750e86, merged as 945210d): read names out of `(missing: a, b)` and the JSON `missing` array, identifier-shaped names first ("value"/"effort" are English too), `X must be set` for identifier-shaped X. A field the call already carried stays a value problem; denials still win. 15 new tests, 8 of them fail on the old classifier.

## Reusable rules

1. When a task says "handle the error X", find the code that PRODUCES X (same host: `C:\projects\taskmanager` here) and take the literal strings and body shape from there. A comment's quote is a paraphrase until proven otherwise.
2. The probe is cheap and decisive: a throwaway xunit `[Theory]` that prints the classification of the real strings, deleted before the review ends. Do it before reading the 900-line test file; green tests only prove the fixtures match.
3. Unknown stays unknown: the MCP wrapper between the server and the agent (what `is_error` text the agent actually sees) was not observable from a headless session. Say so in the confidence comment instead of claiming the wording is verified.
4. For a list-shaped error ("missing: value, effort, intent_confidence") the gap is the first listed field the call did not carry, preferring the unusual identifier over plain words.

## Connections

- Same family as the review checks "PATTERN-CONSISTENCY-VS-EXPLICIT-NEW-AC" and "DOD-ASSERTS-PRE-EXISTING-PROTECTION": a claim inherited from the ticket text is checked against the code that owns the behaviour.
- The agent-lane denial (`agents cannot move or create tasks in 'testing' lanes`) is deliberately a Denial, not a gap, even when it also carries a `(missing: ..)` list.
- <ci-account> `gh` token for jengo-agi reviews: vault entry (confirmed working 2026-10-17); the default shell GH_TOKEN is <ambient-account> and cannot see the repo.
