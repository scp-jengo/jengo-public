---
title: A backlog task at low orderindex can be an intentional re-scope, not just an accidental re-queue
source: task 869ekj972, a client Insights, 2026-08-19
type: pattern
date_integrated: 2026-08-19
tags: [clickup, refinement, low-end-blind-spot, status-reconciliation, a client-platform]
relevance_to_jengo: refines the existing LOW-END BLIND SPOT check used in every backlog-refinement dispatch
---

# Intentional re-scope via follow-up comment vs. accidental re-queue

## Core Claims
1. A task sitting at `backlog` with a comment thread showing a merged PR, an approved review, and a "verified — Done" QA comment is not automatically a re-queue bug (`jengoagi-orchestrator-requeues-already-shipped-tasks.md`, `rule-based-status-reconciler-stale-linked-pr.md`).
2. A distinct, legitimate cause exists: an agent (or human) can deliberately leave the task at `backlog` and post one more comment proposing a **narrower-scope predecessor is done, broader follow-up work should continue under the same task ID**, explicitly reasoning "why backlog" in that comment.
3. The two cases are told apart by content, not orderindex: an accidental re-queue has no comment explaining the regression; an intentional re-scope has a comment that (a) explicitly acknowledges the original ask is done and (b) proposes new Done-when/How-to-test criteria for a different, broader deliverable.

## Key Concepts
- **Accidental re-queue** — orchestrator/reconciler bug silently resets status with no accompanying rationale comment. Already well documented.
- **Intentional re-scope** — a human-legible design decision, captured in-thread, to keep using one ticket ID as the vehicle for a chain of increasingly-general work (narrow bug fix → systemic cleanup of the same fix pattern). Not a bug; refinement should honor it.

## Architecture / Mechanism
On task 869ekj972 ("Search the register" footer button): the original narrow bug (transparent-outline button) was fixed in PR #1114, merged into `develop` (verified via `gh pr view` + `git merge-base --is-ancestor`), reviewed, and live-QA'd as Done on 2026-08-19. A final comment then proposed consolidating the resulting CSS fix-debt (two now-duplicated scoped overrides — `.bi-reg-bar` and `.site-footer__cta-actions` — doing the same thing) into one shared rule, explicitly reasoning "the urgent bug is already fixed, but the broader CTA styling pattern still deserves a small cleanup pass ... Why backlog: ...". Reading the live CSS confirmed the technical claim (two near-identical override blocks now exist in `brand-home.css`, ~L1069 and ~L1089) — the follow-up wasn't speculative scope creep, it was accurate.

## Implications for Jengo
The existing LOW-END BLIND SPOT branch (never-verified→`feedback`; verified+passed→`testing`; verified+failed→`todo`) assumes the ONLY two live outcomes are "close out at the original scope" or "reject." It's missing a third: verified+passed-AND-intentionally-re-scoped→`refined` (rewrite title+description for the NEW scope, but still post one comment closing out the OLD scope explicitly so the resolution isn't lost). Applying the existing branch naively here would have meant moving to `testing` — which would silently discard the follow-up comment's technical content and require a future agent to re-discover it from scratch.

## Connections to Existing Knowledge
- `jengoagi-orchestrator-requeues-already-shipped-tasks.md` — the accidental counterpart to this pattern; read both before assuming either.
- `rule-based-status-reconciler-stale-linked-pr.md` — same family, cites stale PR link rather than a real regression.
- `a client-scoped-css-fix-debt-pattern` (referenced in prior 869ekj972 memory) — the general CSS-duplication root cause this follow-up scope targets.

## Actionable Takeaways
Before treating a low-orderindex backlog task with merged-PR comments as either "stale re-queue bug" or "closed, move to testing": read the LAST comment specifically for an explicit re-scope rationale ("why backlog", "proposed follow-up", "next step should be..."). If present and its technical claim checks out against the live code, refine around the NEW scope (crediting/closing the old one in a comment) rather than mechanically reconciling to `testing`.
