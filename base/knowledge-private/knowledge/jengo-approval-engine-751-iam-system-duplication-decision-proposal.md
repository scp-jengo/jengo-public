---
title: Task 751 (jengo-approval-engine) — iam-system already has 90% of the requested approval engine
source: JengoWork task 751, board 1 (Jengo AGI list), refinement session 2026-09-29
type: pattern
date_integrated: 2026-09-29
tags: [refinement, iam-system, decision-proposal, duplication-check, needs-input]
relevance_to_jengo: a "build a new standalone service" backlog spec can look completely greenfield and still duplicate a mature, already-shipped subsystem in a sibling repo that was never checked because it doesn't share the obvious keyword (task said "approval" and checked a client's `ApprovalController`, but never grepped iam-system)
---

# Task 751: jengo-approval-engine vs iam-system's AccessRequestService

## Core Claims
1. Task 751 asked to scaffold a brand-new standalone repo (`jengo-approval-engine`) for generic multi-step approve/reject/escalate workflows, with its Technical notes explicitly ruling out only ONE adjacent implementation (a client's unrelated in-memory `ApprovalController`).
2. `iam-system` (`owner/iam-system`, local clone `C:\projects\iam-system-base`) already has a materially more complete approval engine: `AccessRequestService` + `WorkflowTemplate` + `ApprovalStep` entities — multi-step, quorum-based (N-of-M), role/user approvers, audit logging, email notification, auto-expire, auto-approve rules. Files: `src/IAM.Infrastructure/Services/AccessRequestService.cs`, `src/IAM.Core/Entities/WorkflowTemplate.cs`.
3. The two are NOT a clean drop-in substitute for each other: iam-system's `Requester`/`Approver` fields are `Guid` foreign keys into IAM's own Users/Tenant tables — a consumer must already be an IAM tenant with real IAM user accounts. Checked (grep, zero hits): a client Insights has no iam-system integration today, so this coupling is not free.
4. the owner himself flagged the fork on the ticket ("is this not something that needs to be done in the iam system?") — a genuine either/or the refinement pass could investigate but not unilaterally decide, since it's a product-positioning call on iam-system (an "Auth0 alternative" with its own roadmap), not just a code-reuse question.

## Key Concepts
- **Keyword-based duplication checks are insufficient.** The task's own Technical notes did a "grep for ApprovalController" style check and missed iam-system entirely because iam-system's class is named `AccessRequestService`, not anything containing "approval" as a controller name — the approval-step type IS called `ApprovalStep`, but nothing in task 751's own scoping process apparently grepped for it.
- **A Decision Proposal is the correct output for an architecture fork discovered during refinement**, per the skill's existing guidance — but this is a variant where the fork was raised by the human (via a ClickUp comment) rather than found independently. The refinement work here was: verify the human's hunch is correct (it was, more so than expected), map the actual coupling costs of the "reuse" branch, and answer with named options + a recommendation, not just confirm "yes you're right" and stop.

## Key Relations
- iam-system's `AccessRequestService` duplicates ~80% of what task 751 asked for (steps, quorum, audit, notify, auto-expire) — MORE than task 751's own simplified scope (no quorum, no auto-expire, no audit log, no notifications in the current Done-when).
- Coupling cost (option B: extend iam-system) is currently entirely theoretical since no real consumer (a client, NewCo) is an IAM tenant yet — this tipped the recommendation toward "ship the small standalone service now (option C), evaluate consolidation once a real consumer exists" rather than a big iam-system redesign today.

## Architecture / Mechanism
n/a — this is a scoping/duplication-detection finding, not a technical mechanism.

## Implications for Jengo
- When refining ANY "build a new standalone service for X" backlog ticket, grep sibling repos for the DOMAIN CONCEPT (e.g. "approval", "workflow", "step", "quorum"), not just the literal class/controller name the ticket's own Technical notes already ruled out. The ticket author (a prior session or the owner) checking one adjacent repo is not evidence no others were missed.
- iam-system is turning into a real shared-infrastructure candidate for identity-adjacent concerns (access requests, delegation, emergency override — all already exist there: `DelegationService.cs`, `EmergencyOverrideService.cs`, `PrivilegedAccessService.cs`). Any future "build a standalone X service" ticket touching authz/approval/delegation-shaped concerns should check iam-system first.

## Connections to Existing Knowledge
- Relates to the refinement skill's existing "DECISION PROPOSAL not bare diagnosis" pattern (`todo-task-own-dod-requires-pre-implementation-human-goahead.md`, `refinement-decision-proposal-not-bare-diagnosis-1573.md`) — same mechanism, applied to a case where the human raised the fork first.

## Actionable Takeaways
- Posted a 4-option-minus-one (A/B/C, no D) Decision Proposal as a JengoWork comment (id 17366) naming the real duplication, the real coupling cost, and a recommendation (C: ship standalone now, evaluate consolidation once a real consumer exists). Task moved to `needs input` — correctly, since the call is a product-positioning judgment, not a technical fact I could resolve myself.
- Next session picking this up should NOT re-run the investigation — just read the owner's A/B/C reply and proceed accordingly.
