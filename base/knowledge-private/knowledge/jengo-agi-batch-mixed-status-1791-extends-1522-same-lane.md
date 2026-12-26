---
title: A "batch scan/dispatch" backlog ticket on JengoWork board 1 is often a scoped extension of an already-shipped sibling, not new territory — check by behavior noun, not migration footer
source: JengoWork task 1791 refinement, 2026-09-07
type: pattern
date_integrated: 2026-09-07
tags: [jengo-agi, orchestration, refinement, sibling-precedent, batch-pickup, agent-coordinator]
relevance_to_jengo: JengoWork board 1 (Jengo AGI) is Jengo's own dispatch substrate — its backlog
  fills up with iterative asks about the same handful of subsystems (poller, batching, evidence
  gate). Treating each as greenfield wastes an Explore sweep and risks specifying something
  already partially built.
---

# Batch-scan/dispatch tickets on board 1 are usually incremental, not greenfield

## Core Claim

Task 1791 ("when scanning for tasks to pick up, find the boards/lanes with the most pickup-able
tasks and batch-process them in one session — e.g. two backlog refinements + a todo + a review
together") looked like a fresh architecture request. A plain `grep -ri "batch pickup"
jengo-knowledge-private/knowledge/` found `jengo-agi-batch-pickup-stale-logfilepath-evidence-gate-leak-1522.md`
within seconds, which documents that JengoWork task 1522 ("pick up to 5 tasks from one board lane
in a single session," PR #149) had **already shipped** same-lane batching and was sitting at
`testing` when 1791 was filed. 1791 is a genuine, non-duplicate follow-up (it asks for
**cross-lane** batching — mixing backlog+todo+review — plus board-priority scanning, whereas 1522
only ever batched identical-status tasks), but drafting its spec without that context would have
either (a) redundantly re-specified same-lane batching, or (b) missed that the correct
implementation surface is `OrchestrationService.CollectBatchMatesAsync`/`IsBatchMate`, an existing
narrow filter to relax, not new infrastructure to build.

## Why the existing pitfall #61 (migration-footer sibling check) doesn't cover this

Pitfall #61 in `clickup-refinement.md` triggers on a "Migrated ... original task `<id>`" footer —
a structural marker. Task 1791 had no such footer; it's an organically-filed ticket describing a
*behavior*, not a migrated duplicate. The sibling-precedent risk is the same shape (drafting a
spec in ignorance of a resolved/in-flight sibling), but the trigger has to be semantic (does this
ticket's core verb/noun — "batch," "scan," "pick up," "evidence gate," "cooldown" — already have a
recent knowledge-base entry?) rather than structural.

## Generalization

For ANY JengoWork board-1 (Jengo AGI) backlog ticket describing orchestration/dispatch behavior:
before Explore-delegating into the ~8,000-line `AgentCoordinator.cs`/`OrchestrationService.cs`
codebase cold, grep `jengo-knowledge-private/knowledge/` for the ticket's own behavior noun
(batch, cooldown, evidence gate, dispatch, poller, prompt, guard, etc.) — this codebase's own
recent feature work is unusually well-documented there (jengo-agi being Jengo's own substrate
means every PR against it tends to get a knowledge note), so a "new" ask is disproportionately
likely to already have a directly relevant sibling note, complete with file:line pointers that
save the Explore sweep entirely.

## Connections to Existing Knowledge

- `jengo-agi-batch-pickup-stale-logfilepath-evidence-gate-leak-1522.md` — the sibling this
  finding is about; also documents the shared-mutable-`LogFilePath` risk that will resurface once
  1791's heterogeneous batching ships (named explicitly in 1791's Technical notes as a thing to
  re-check).
- `jengo-agi-on-demand-dispatch-endpoint-bypasses-poller-guards-1182.md` — same family of
  "jengo-agi's own architecture has more parallel/adjacent paths than a first read suggests."
- `refinement-migrated-ticket-original-task-id-reveals-stale-existing-prs.md` (pitfall #61) —
  the structural sibling-check this generalizes to a semantic one.

## Actionable Takeaways

- Before drafting any board-1 orchestration-behavior spec, run one grep pass over
  `jengo-knowledge-private/knowledge/` for the ticket's core behavior noun(s) — cheap, and it
  either confirms greenfield or hands you the exact extension point plus a known gotcha to
  reference in Technical notes.
- When the sibling is a shipped-but-narrower feature (not a duplicate), name it explicitly in the
  new ticket's Problem/Technical notes as "builds on task N" — this keeps the review session
  honest about what's actually new scope vs. what's reused plumbing.
