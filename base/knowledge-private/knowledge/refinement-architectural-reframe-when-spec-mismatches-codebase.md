---
title: Refinement — Architectural Reframe When Spec Mismatches Codebase
source: refinement of ClickUp 869cpkj63 (Trip Planner Booking Priority)
type: pattern
date_integrated: 2026-05-01
tags: [refinement, clickup, architecture-mismatch, reframe, budget]
relevance_to_jengo: orchestration-time pattern; affects backlog refinement quality whenever a ticket author assumes a different architecture than what the codebase implements
---

# Refinement — Architectural Reframe When Spec Mismatches Codebase

## Core Claims

1. Backlog ticket authors often write specs against an *assumed* architecture, not the architecture the codebase actually has.
2. The refinement must call this out explicitly AND reframe the integration point, not silently translate.
3. The reframe note adds ~120-180 chars of justification prose that is NOT in the Phase 2.6 budget skeleton, pushing borderline-budget tasks into trim hell.

## Trigger Signal

Ticket text contains architectural verbs/nouns that don't exist in the predecessor stack:
- *"Modify the prompt to include..."* + codebase has rule-based scoring (not LLM)
- *"Add an LLM call to..."* + codebase is deterministic
- *"Configure the AI agent..."* + codebase is a static catalog
- *"Add a webhook..."* + codebase is poll-based

Detection: in Phase 2 (codebase analysis), if the Explore report says "NO LLM/no AI/rule-based/deterministic" while the ticket body uses LLM-prompt vocabulary, this pattern fires.

## The Reframe Move

Two sentences in the lead paragraph:
1. Name the codebase reality: *"the rule-based `ItineraryGenerator` (NOT LLM)"*
2. Reference the preserved comment for the original (now-rejected) framing: *"original spec preserved as comment"*

Then in Backend Requirements, name the actual integration point: *"prepend to `BuildVariant` candidates BEFORE `CompositeScore`"* — a method+location, not a prompt template.

## Budget Impact

The reframe note costs ~120-180 chars not modeled in Phase 2.6's `fixed_cost = 180 + 70*P + 120*E + 140 + 45*B`. For a P=3 / E=1 / B=5 task (typical mid-stack refinement), the per-section cap drops from ~440 to ~400 with the reframe added. Task 869cpkj63 needed 8 trim passes (4524 → 2483 chars) despite firing comment-preserve correctly, because the BE section had to carry both the entity schema AND the reframe explanation.

**Rule of thumb:** if the reframe applies, add 150 to fixed_cost upfront. Re-divide the per-section cap. If it drops below 350, fold testing into acceptance criteria from the start.

## Implications for Jengo

- Phase 2 (Explore) prompt should explicitly ask: *"Does the codebase use the architecture the ticket assumes (LLM, webhooks, message queue, etc.)? If not, name the actual mechanism."*
- Phase 2.6 budget formula should add a `+ 150 if architectural_reframe` term.
- The clickup-refinement skill should add a `Reframe note` row to the budget skeleton table for the architectural-mismatch class.

## Connections to Existing Knowledge

- `feedback_misattributed_integration_tests.md` — sibling pattern (test architecture mismatch)
- `knowledge/refinement-verify-ticket-counts.md` — sibling pattern (numeric mismatch)
- `feedback_explore_missing_base_repo.md` — Explore-level fallback patterns
- Pitfall #13 (greenfield with stacked predecessors) — adjacent: when the codebase doesn't implement what the ticket assumes because predecessors haven't merged yet

## Actionable Takeaways

1. Add an architectural-mismatch detector to the Phase 2 Explore prompt template.
2. Update `clickup-refinement.md` Phase 2.6 budget table to include `+ 150 if architectural_reframe`.
3. When firing the reframe move, lead with codebase reality + reference the preserved comment for the original framing — never silently rewrite.
