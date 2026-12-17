---
title: Greenfield prerequisite deferral: implement the audit items that have substrate, defer the rest with reasons
type: pattern
tags: [orchestration, audit-tasks, scope-management, greenfield, performance]
---

# Greenfield prerequisite deferral

## Context

A broad "should-do" audit task (performance optimization, security audit, accessibility audit) arrives in a greenfield codebase and prescribes work for features that do not exist yet: "Redis caching" with no Redis dependency and a scale that fits in process memory, "LLM streaming" with no LLM endpoint, "load test 1000 users" with no deployed environment. Bundling every phase into one PR is structurally impossible because half the prerequisites have not shipped.

## Pattern

1. Inventory what is real: read the source and catalogue actual endpoints, services, models and components.
2. Classify each bullet: implementable now; premature (over-engineering for current scale); blocked (prerequisite feature missing, name the blocker); out-of-band (needs a deployed environment or external infrastructure).
3. Open a narrow PR (aim for 12 files or fewer) containing only the implementable items.
4. In the task comment list every deferred item with its category and a one-line reason, and recommend separate backlog tasks.
5. Move the task to review. The PR honors the spirit of the ticket without fake compliance.

This avoids huge PRs that force every sibling branch to rebase, and surfaces prerequisite dependencies for a human decision. At refinement time the same idea applies: narrow the spec to what depends only on shipped foundations.

## Trigger

Two or more bullets prescribe features whose prerequisites are missing from the repo.

## Anti-patterns

- Adding a cache package and abstraction "for future use" when there is no scaling pressure.
- Stubbing an endpoint that returns dummy data so the ticket "feels" satisfied.
- Committing a load-test script with no environment to run it against, which rots.
