---
title: Application Builder JDL-00 reconciliation (task 4233) - new core with five seams; Knowledge graph is not the definition registry; first attempt answered the wrong question
source: JengoWork task 4233 (board 80), review round 2, 2026-10-09; docs in proposals/2026-09-application-builder/
type: discovery
date_integrated: 2026-10-09
tags: [application-builder, jdl, reconciliation, hazina, knowledge, agi, cloud-workspace, architecture, review-failure-mode]
relevance_to_jengo: Every later Application Builder seed (#4234-#4270) starts from this positioning; the failure mode of the first attempt recurs on any "reconcile X with N systems" task
---

# Application Builder JDL-00: what the reconciliation found

Deliverables: `proposals/2026-09-application-builder/` (PROPOSAL.md index, ARCHITECTURE.md, REUSE-MATRIX.md, IMPLEMENTATION-PROPOSAL.md, generated TASK-INDEX.md, `verify-reuse-matrix.py`). Commit 3f802654. Task #4233 in review; the owner's decisions D1-D4 pending.

## Core claims

1. **No seed is fully covered by existing work.** Of 37 seeds: 0 REUSE, 7 EXTEND (UI-02, WF-05, RT-01, RT-03, RT-04, RT-05, RT-06), 30 BUILD-NEW. Reuse sits at five seams: AGI (orchestrate and audit), Cloud Workspace (host), Hazina (LLM/agents library, event-log foundation), JengoKnowledge (context in, docs out), IAM/TaskManager/jengo-components (identity, MCP, Studio shell, UI primitives). Visit Platform is the hand-built proof of the preset/variant pattern, not a dependency.
2. **The Knowledge graph is not the definition registry.** JDL-01 named #4124 as "candidate graph substrate"; rejected: `KgEntity` is mutated in place (history = per-mutation `BeforeJson`), only entities have a caller-supplied `ExternalKey` (relations have none), classes are project-scoped inferred ontology URIs, and the registry would put one SQLite service on every running app's hot path. Knowledge receives read-only projections only. Re-check if #4009 (Git-parity versioning) lands graph-level versions.
3. **`Hazina.EventSourcing` is the registry/run-log foundation** (append-only SQLite events with aggregate and correlation ids) but has no expected-version append and no snapshots; RT-01 extends it. Hazina's `WorkflowEngine` has no persistence/resume code, so it is not the WF-03 engine. No Hangfire/Temporal/Quartz exists in any Jengo repo.
4. **AI stage runner is bounded by the Cloud Workspace licensing principle** ("we sell compute and orchestration, never Claude tokens"; no credential relay). Customer-facing pipeline stages therefore run on an API key through Hazina (metered), while AGI's Claude Code sessions stay the internal workforce and the audit/trace plane. RT-04's "through AGI rather than a parallel stack" is read as one orchestrator plus one in-process library, not two.
5. **Three kinds of template must stay separate:** code starters (jengo-components #712-#715), workspace catalog (Cloud Workspace #3623), JDL definitions (new registry). The first draft's "blueprint registry" merged them.
6. **TaskManager's condition tree already encodes "absent = unconditional"** (#4566: null `ConditionsJson` = unconditional), the same rule as JDL-04's optional `when`; use the same shape.

## Key relations

- Interpretive (not generative) runtime makes preview, deploy and rollback pointer moves (environment -> registry version).
- Gaps no seed owns: G1 app data layer, G2 resolver/compile stage, G3 pipeline cost guard, G4 Studio shell, G5 component-library governance.
- Unbuilt neighbours (#4075, #2576, Design Intelligence #4827-#4836) are "coordinate, do not depend"; #4174 (review) and #3927 (acceptance) are unfinished but off the P1-P3 critical path.

## The failure mode of the first attempt

The 2026-09-27 draft answered "how do we provision a new tenant" (IAM + knowledge + AGI + VPS + DNS) for a ticket whose title and acceptance criteria enumerated six systems and 37 seeds. It named other systems, mapped none of the seeds, and then asked the owner for four provisioning decisions, which were stamped onto three seed tasks as blockers. The reviewer measured it as 0 of 37 seeds mapped, 2 of 6 systems present.

## Implications for Jengo

- For any "reconcile / map / audit X against N things" ticket: turn the title and ACs into a machine-checkable coverage list **before writing**, and keep the checker with the deliverable. `verify-reuse-matrix.py` checks 37 seed rows, named overlaps, six system sections and resolves every cited `#id` live (also catches stale status claims).
- Do not ask a human to decide things that the ticket did not ask (the four provisioning decisions cost a "Blocked: input required" round and misleading comments on seeds). Ask only the blocking decisions; ship defaults for the rest.
- When a superseded document's decisions were copied onto other tickets as comments, correct them in place (comments are immutable on JengoWork, so post a correction).

## Connections

- Visit Platform tenancy precedent: `proposals/2026-09-visit-platform-multitenant/TENANCY-BESLISDOCUMENT.md` (same proposal-folder convention, decision recorded in the document).
- JengoWork lane gate for TODO sessions (todo->busy, own comment, busy->review): [[jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789]].
- Shared knowledge clone drift: push via throwaway worktree on the remote tip (memory: jengo-knowledge-private shared clone diverged).

## Actionable takeaways

1. Before refining or building any Application Builder seed, read REUSE-MATRIX.md for its verdict and linked tasks.
2. After the owner answers D1-D4: file spikes S1-S5 and the gap tasks (G1-G5) in backlog, create `<github-org>/jengo-app-builder` (human step), release JDL-01 first.
3. Re-verify AGI and Knowledge claims against the deployed versions when RT-04 / RT-01 are refined (local checkouts lag).
