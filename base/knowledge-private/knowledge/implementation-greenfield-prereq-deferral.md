---
title: Implementation Pattern — Greenfield Prerequisite Deferral
source: ClickUp 869cp02ku (Trip Planner Performance Optimization), 2026-04-28
type: pattern
date_integrated: 2026-04-28
tags: [orchestration, audit-tasks, scope-management, greenfield, performance]
relevance_to_jengo: Companion to refinement-greenfield-stacked-predecessors.md — applies at IMPLEMENTATION time, not refinement time.
---

# Implementation Pattern — Greenfield Prerequisite Deferral

## Context

A SHOULD-class audit task ("Performance Optimization", "Security Audit", "Accessibility Audit") arrives at a greenfield codebase. The task description prescribes optimizations for features that do not yet exist:

- "Redis caching" — but no Redis package, and current scale fits in process memory
- "LLM streaming" — but no LLM endpoint exists in the repo yet
- "Load test 1000 users" — but no deployed environment exists to load-test

ClickUp comments are empty, so the literal `audit-style` exception in the orchestration prompt (which requires reviewer feedback) does not strictly apply. But the *spirit* does: bundling all phases into one PR is structurally impossible because half the prerequisites haven't shipped.

## The Pattern

1. **Inventory what is real:** Read every source file. Catalogue the actual surface area — endpoints, services, models, frontend components.
2. **Classify each task description bullet:**
   - **Implementable now** (has prerequisite code): execute in this PR
   - **Premature** (would over-engineer for current scale): defer with reason
   - **Blocked** (prerequisite feature missing): defer with reason + name the blocker
   - **Out-of-band** (requires deployed env / external infra): defer with reason
3. **Open a NARROW PR** containing only the *implementable now* items. Aim for ≤12 files.
4. **In the ClickUp comment**, list every *deferred* item with its category and a one-line reason. Recommend filing separate backlog tasks for them.
5. **Move task to `review`.** The PR honours the spirit of the original ticket without inventing fake compliance for items that don't yet have substrate.

## Why this matters

- **Avoids 40h sprint-PRs that step on sister branches.** Trip Planner has 4 open agent PRs touching `Program.cs` simultaneously. A sprawling perf PR forces every sister to rebase.
- **Surfaces prerequisite dependencies for human review.** "Redis distributed cache: premature for single-instance scale" is information the human can decide to act on or shelve.
- **Honours `feedback_audit_tasks_are_findings_plus_backlog.md`** even when the literal trigger condition (reviewer feedback in comments) is absent.

## Companion to refinement-greenfield-stacked-predecessors.md

That pattern says: at *refinement* time, gate the spec on predecessor task IDs.
This pattern says: at *implementation* time of the broad audit task, execute the available portion + defer the rest with explicit reasons.

Together they form a two-stage protocol for handling broadly-scoped tickets at greenfield-repo stage:
- **Refinement:** narrow the spec to what depends only on shipped foundations
- **Implementation:** execute that narrow spec; comment-defer everything else

## Trigger

When you read a SHOULD-class audit/optimization task and find ≥2 description bullets prescribe features whose prerequisites don't exist in the repo.

## Anti-pattern

- Adding a Redis package + cache abstraction "for future use" when no scaling pressure exists. Premature optimization that adds operational complexity.
- Stubbing an LLM streaming endpoint that returns dummy data so the task description "feels" satisfied. Fake compliance.
- Writing a k6 script committed to the repo without an environment to run it against. Dead code that rots.
