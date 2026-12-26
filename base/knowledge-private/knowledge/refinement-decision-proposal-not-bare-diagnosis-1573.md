---
title: Refinement decision-gate must ship a proposal, not a bare diagnosis
source: JengoWork task 1573 (Jengo AGI board)
type: pattern
date_integrated: 2026-09-05
tags: [jengo-agi, refinement, needs-input, taskmanager, attachments, prompt-engineering]
relevance_to_jengo: Fixes a recurring anti-pattern in Jengo's own refinement pipeline — the exact mechanism that produced the AI-SEO Reddit-presence bounce family (1514/1515/1516) and cost a needs-input round-trip per decision.
---

# Refinement decision-gate must ship a proposal, not a bare diagnosis

## Core Claims

1. `BuildBacklogTaskPrompt`'s decision-gate branch (AgentCoordinator.cs) used to instruct the
   refinement agent to post a bare open question ("this needs the owner's call") before moving
   a task to `needs input`. That single round-trip-per-decision pattern repeated across the
   AI-SEO Reddit-presence family (1514/1515/1516) before task 1513 was manually re-refined
   with named options A/B/C + a recommendation — after which the owner answered with one letter.
2. The fix is not "route fewer things to needs input" — the owner's own clarifying comment on
   1573 confirms a genuine either/or is still correctly `needs input`. The fix is "never
   arrive there empty-handed": always ship Context + 2-4 named options with trade-offs + a
   recommendation + an explicit one-letter-answerable question before the status changes.
3. A recommendation is not a guess bolted onto the end — it is the stated conclusion of the
   same code-reading pass that discovered the fork in the first place. The reading already
   happened; only the willingness to commit to a conclusion was missing.
4. TaskManager already has a real, working file-attachment mechanism, undocumented in any
   prompt before this task: `POST/GET {jengoWorkBaseUrl}/api/items/{itemId}/attachments`
   (`TaskManager.Api/Controllers/AttachmentsController.cs`) — NOT the ClickUp-v2-shaped
   `/api/v2/task/{id}/attachment`, which does not exist on that host. Real ClickUp has its
   own separate, long-standing `/api/v2/task/{id}/attachment` endpoint.
5. `reportlab` is already installed on the orchestration host's Python — a short 1-2 page
   proposal PDF (context + `Table`/`Paragraph` flowables for a comparison) needs no new
   dependency.

## Key Concepts

- **Decision proposal**: the four-part structure (Context / 2-4 named Options with
  trade-offs / Recommendation / explicit Question) that must exist before a decision-blocked
  task moves to `needs input`.
- **Bare diagnosis**: the anti-pattern this replaces — naming that a decision is needed
  without proposing an answer.

## Architecture / Mechanism

`BuildBacklogTaskPrompt` (private → internal, `Services/AgentCoordinator.cs`) now builds an
`attachmentEndpointNote` conditional on `work.Source` (same pattern already used for the
`valueEffortRequirement` JengoWork-only block) and splices it into the decision-gate bullet.
`JengoAGI.Tests/AgentCoordinatorBacklogDecisionProposalTests.cs` asserts the rendered prompt
text directly (grep-assertion style, matching task 1570's own testing-checklist guidance) —
this repo has no HTTP-mock scaffolding to exercise a real dispatched session, so asserting on
the prompt string itself is the established substitute (see
`jengo-agi-isolated-harness-verify-without-booting-live-orchestrator.md`).

## Implications for Jengo

- Any future decision-gate-shaped bounce (in `BuildTodoTaskPrompt`'s or
  `BuildReviewTaskPrompt`'s own design-decision gates — NOT touched by this task, which was
  scoped to refinement only) should probably converge on the same four-part shape, for the
  same reason: the investigation that finds the fork already contains enough information for
  a recommendation.
- Before assuming a tool/endpoint doesn't exist ("file the counterpart task"), grep the
  actual backing repo's controllers — TaskManager's attachment endpoint had existed and
  worked (confirmed via `AttachmentsApiTests.cs` + this session's live upload/GET/re-verify)
  the whole time; task 1573's own description assumed it might not.

## Connections to Existing Knowledge

- [[jengo-agi-isolated-harness-verify-without-booting-live-orchestrator]] — same
  grep-assertion/no-live-dispatch testing philosophy applied here to a prompt-text change.
- [[jengowork-f24-evidence-gate-wrong-attachment-endpoint-459]] — the OTHER known
  attachment-endpoint confusion on this host (the evidence-gate's auto-upload call hitting a
  wrong, nonexistent ClickUp-v2-shaped path); same root confusion (v2-shaped vs. native path),
  different caller. Worth a future pass reconciling both callers against one documented
  constant instead of two independently-discovered correct paths.

## Actionable Takeaways

- When refining a decision-blocked task, always produce a proposal before touching status.
- When implementing anything that needs to attach a file to a JengoWork task, use
  `POST {base}/api/items/{itemId}/attachments` (multipart, field `file`) — never guess at a
  `/api/v2/...` shape for attachments.
- `python -c "import reportlab"` before reaching for any heavier PDF toolchain on this host.
