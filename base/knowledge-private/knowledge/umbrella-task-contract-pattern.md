---
title: Umbrella-task contract pattern — the umbrella's contribution is the contract doc itself
source: Task 869d7x2fn execution (pSEO Velocity Integration), 2026-05-10
type: pattern
date_integrated: 2026-05-10
tags: [orchestration, clickup, umbrella-task, contract-first, integration-planning]
relevance_to_jengo: directly affects how Jengo executes umbrella tasks with N subtasks
---

# Umbrella-task contract pattern

## Core claim

When a ClickUp parent task ("umbrella") has N subtasks AND the parent's description references a planning doc that does not yet exist in-repo AND subtask agents are already mid-flight, the umbrella's correct deliverable is **the contract doc itself**. Not code. Not "review the subtasks". The contract.

## Why this matters

Subtask agents in autonomous mode work from whatever the orchestrator hands them — usually the ClickUp prose alone. Without a written contract, each subtask agent re-derives field names, thresholds, and shared state from the inline description. Two subtasks running in parallel will drift on details that should be identical:

- Field names on shared models (`Sprint.PageBudget` vs `Sprint.PageLimit`)
- Threshold values when description says "≤50 pages" but doesn't fix DR cutoff exactly
- API endpoint shapes when one subtask owns the handler and three other subtasks call it
- Feature-flag names when each wave needs its own flag

By the time the second wave's PRs open, reconciliation cost exceeds the cost of writing the contract at the start. Worse: silent drift means subtask reviewers approve PRs that look fine in isolation but fight each other at integration.

## When to recognize this pattern

Signals (any 2+ ⇒ umbrella's contribution is the contract doc):

1. **Umbrella status = todo.** Not a "monitor the subtasks" exercise.
2. **Description references a planning doc by path** (e.g. `docs/X_PLAN.md`, `ARCHITECTURE.md` for the feature) that does not exist in-repo.
3. **Subtask count ≥ ~6** — small umbrellas can stay coordinated through the inline description; large ones cannot.
4. **At least one subtask PR is already open** — confirms agents are working without the contract.
5. **The description contains a structured taxonomy** (rules, phases, models, services, endpoints, frontend surfaces) — exactly the shape that needs pinning.

## Anti-pattern: implementing the umbrella as if it were a leaf task

Tempting to read "Integrate Zovo One findings into SEO God" and start writing `VelocityGuardService.cs` directly. This is wrong because:

1. The 18 subtasks already each own a slice. Coding the umbrella creates a 19th, conflicting slice.
2. Subtask reviewers cannot review the umbrella code without simultaneously reviewing 18 children — review bandwidth collapses.
3. Feature flags / phased rollout cannot work if the umbrella ships everything at once.

## Anti-pattern: silent-exit "umbrella has no PR work"

Equally wrong. The umbrella DOES have work — the contract — and skipping it leaves the silently-drifting subtasks to their own devices.

## The contract doc — minimum sections

For a 18-subtask integration of this shape, the contract must include:

1. **Why** — the externally-published source the work derives from (so reviewers can sanity-check the framing).
2. **The hard rules** as a numbered table with thresholds, not prose.
3. **State models** with field names, types, and primary keys.
4. **Service contracts** with method signatures (single-line pseudo-C#) — not full implementations.
5. **API endpoints** as a table mapped to owning step.
6. **Frontend surfaces** mapped to owning step.
7. **Phased rollout** with feature-flag names and the subtask-to-wave mapping.
8. **Subtask index with current PR status** — gives the next agent walking into this a navigation map.
9. **Open / deferred decisions** explicitly tagged to the steps that own them — prevents scope creep into the contract doc itself.

A contract doc following this structure is reviewable as a standalone PR (no code), provides the missing reference for the existing forward-compatible subtask PRs, and doesn't block any subtask from continuing.

## Concrete instance — task 869d7x2fn (2026-05-10)

- Umbrella: "pSEO Velocity Integration (Zovo One field-report findings)"
- Description referenced: `docs/PSEO_VELOCITY_INTEGRATION_PLAN.md` — did not exist
- Subtasks: 18
- Open subtask PRs at start: #479 (audit, Step 2), #480 (gate panel, Step 10) — both forward-compatible against an unwritten contract
- Action: wrote the canonical plan doc, opened PR #481
- PR #481 cites both subtask PRs and explains how the deferred decisions (Section 12) cover the wave-C+ work

## Implications for Jengo

When the orchestrator hands Jengo an umbrella task matching this shape:

1. **Phase 1 (Read & Understand) extension:** explicitly check whether the description names a planning doc by path; if so, check whether it exists.
2. **Phase 2 (Determine Task State) extension:** add a fourth scenario alongside A/B/C — **Scenario D: umbrella-with-missing-contract.** Action = write the contract doc, not implement code.
3. **Worktree allocation** still applies — write the doc in a feature branch, open a PR, move umbrella to review. No deviation from standard ClickUp protocol.
4. **PR description links every existing subtask PR** so reviewer sees the doc's reverse-compatibility with already-shipped work.
5. **Umbrella ClickUp comment names the deferred decisions** so they are visible at the umbrella level even though they are owned by leaf tasks.

## Connections

- `skills/jengo-integration.md` — this pattern applies to "session ends with meaningful new operational pattern" trigger; documenting it here is the integration.
- `skills/clickup-refinement.md` — refinement skill operates on individual leaf tasks; this pattern operates one level up at the umbrella.
- Reflection log entry 2026-05-10 (Step 10 forward-compat) — same field-report, leaf-level instance of building against an unwritten contract; this knowledge doc is the contract that retroactively justifies that approach.

## Failure mode if not applied

Without the contract, subtask drift becomes invisible until wave-C/D integration. Two specific drift modes are likely on this exact umbrella:

1. **R1 threshold drift** — different leaf agents pick `< DR 30` vs `≤ DR 30` vs "low DR" without a fixed value.
2. **Feature flag name drift** — `velocity:soft_gates` vs `velocity:gates_soft` vs `seo:velocity_advisory`.

Both reconcilable but only at PR-merge time, with multiple agents needing to amend their PRs simultaneously. The contract doc costs ~30 minutes to write and prevents both.
