---
title: Review pattern — task spec names a required gate component, implementation substitutes ad-hoc local logic
source: JengoWork task 656 (board 11, jengo-desktop), PR #8, 2026-08-23
type: pattern
date_integrated: 2026-08-23
tags: [code-review, architecture-gap, policy-engine, stacked-pr, jengo-desktop]
relevance_to_jengo: adds a new named review-pattern check to the review protocol's growing checklist (currently ~56 numbered branches in the ClickUpTask_REVIEW dispatch prompt) — catches a fundamental-but-easy-to-miss shape of gap distinct from the ones already documented
---

# Review pattern: spec names a required gate component, implementation substitutes ad-hoc local logic

## Core Claims

1. When a task's own written spec names a SPECIFIC existing component as the required
   enforcement/gate mechanism for a new feature ("Plan gaat door de PolicyEngine (D4)"),
   that naming is a concrete, falsifiable acceptance criterion — not descriptive flavor text.
2. A diff can implement a plausible-looking, independently-reasonable guard (a hardcoded
   blocklist of dangerous command patterns) that fully substitutes for the named component
   while never actually referencing it — zero constructor dependency, zero method call, zero
   import. This passes a build, passes the implementer's own live tests, and can look complete
   on a fast read because SOME gating logic is clearly present.
3. The tell is a grep, not a deep read: search the new file for the named component's class/
   type name. Zero hits across the whole file is definitive — no design nuance can explain away
   a complete absence of any reference.
4. This is worth checking even when the named component's own API doesn't obviously fit the new
   use case (here: PolicyEngine's data-sharing-category model doesn't map cleanly onto an AI
   repair plan's command steps) — a mapping gap is itself part of the finding, not a reason to
   drop it. The fix may require extending the named component, not just calling it as-is.

## Key Concepts

- **Named-gate substitution**: task spec explicitly names component X as the enforcement point;
  diff builds an independent mechanism Y that achieves a similar-looking but architecturally
  disconnected outcome (no shared audit trail, no shared escalation path, no shared consent
  model).
- **Escalation path**: the human-in-the-loop mechanism the named component was built to trigger
  (e.g. `ConsentStore.RegisterServerRequests` surfacing a pending approval in the local UI). An
  ad-hoc substitute typically has no equivalent — a blocked action just returns a status code to
  the API caller with no human ever notified.

## Architecture / Mechanism

In this instance (jengo-desktop's D-series self-configuring node, tasks 649-656, a 7-task
stacked-PR chain): D7 (task 656, PR #8, `AiRepairService.cs`) was specified to route its LLM-
generated repair plan through D4's `PolicyEngine` before execution, escalating to a human when a
step falls outside approved scope. The actual diff has zero reference to `PolicyEngine` or
`ConsentStore` anywhere in `AiRepairService.cs` — it instead defines its own
`private static readonly string[] BlockedPatterns` (registry/security-relevant command
substrings) checked inline during `ExecuteAsync`. A blocked step returns `Outcome = "BLOCKED"`
in the HTTP response body; nothing registers a pending request, nothing surfaces in the consent-
approval UI D3/D4 already built for exactly this "escalate to a human" purpose. The blocklist
itself is reasonably competent security engineering in isolation — but it's a parallel, siloed
mechanism, not an integration with the named gate.

A second, smaller finding in the same PR: the task's bounded-diagnose-context bullet names six
inputs (`probleem, expected, observed, recente wijzigingen, relevante logs, environment`); the
LLM prompt construction includes four of six (problem/expected/observed/environment) and
silently omits "recent changes" and "relevant logs" — even though sibling task D6's own
`repair-audit.jsonl` already has exactly that data sitting on disk, ready to read in. This is an
instance of the already-documented BULLET-TAG-VS-FULL-SPEC / DoD-checklist pattern; the
PolicyEngine-substitution finding above is the novel one.

## Implications for Jengo

- Add this as a new numbered check in the ClickUpTask_REVIEW dispatch prompt's growing pattern
  list (alongside GATE-CONFIGURATION-WRITE-PATH-UNPROTECTED, PARALLEL-IMPLEMENTATION-PATH-
  UNGATED, TASK-NAMED-TOUCHPOINT-IS-ORPHANED-ENDPOINT): whenever a task's own spec names a
  specific existing class/service as the required gate for a new feature, grep the new file(s)
  for that name before forming a verdict — treat zero hits as conclusive, not as something a
  design nuance could excuse.
- Distinct from TASK-NAMED-TOUCHPOINT-IS-ORPHANED-ENDPOINT (869efh21k): that pattern is about a
  task naming the WRONG existing site (the real live path is a different, correctly-gated
  endpoint) — a false alarm once traced. This pattern is the mirror image: the task names the
  RIGHT component, and the diff simply never wires to it at all, building a disconnected
  substitute instead. Don't let the existence of the ORPHANED-ENDPOINT pattern create a reflex
  of "the named touchpoint is probably a red herring" — verify each case on its own evidence.

## Connections to Existing Knowledge

- [[bulk-tag-vs-full-spec-check]] (task 869e9ame5 pattern) — the secondary "missing 2 of 6 named
  context inputs" finding in the same PR is this same checklist-completeness shape.
- [[jengo-desktop-self-configuring-node-d1-d2-shipped]] — project memory tracking the whole
  D-series; updated same session to reflect D3 (todo), D4 (review, fix landed), D5/D6 (todo),
  D7 (todo, this review).
- `jengo-registry-machine/pr-dependencies.md` — "jengo-desktop — Self-configuring node D1->D7"
  section carries the live per-PR status table this finding was appended to.

## Actionable Takeaways

- When reviewing any task whose description names a specific pre-existing class/service by name
  as "the" gate/validator/policy point for new logic, make "grep the new file(s) for that name"
  a mandatory first step, before reading the new guard logic's own internal correctness. A
  well-built local substitute can otherwise absorb the reviewer's full attention while the actual
  spec violation (not using the named component at all) goes unnoticed.
