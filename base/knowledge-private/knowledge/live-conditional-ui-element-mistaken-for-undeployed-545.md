---
title: A conditionally-rendered dashboard control can look "not deployed" when it is actually working as designed
source: JengoWork task 545 (jengo-agi, Add a way to cancel an in-progress agent run), re-queue on 2026-08-30
type: pattern
date_integrated: 2026-08-30
tags: [deploy-verification, live-diagnosis, conditional-ui, false-alarm, jengo-agi]
relevance_to_jengo: prevents wasted re-implementation cycles when a human's live spot-check of a genuinely-shipped feature happens to land at a moment the feature's own precondition isn't met
---

# A conditionally-rendered dashboard control can look "not deployed" when it is actually working as designed

## Core Claims

1. PR #108 (task 545) shipped a Cancel button on jengo-agi's `wwwroot/status.html` and a
   `POST /api/agents/{agentId}/cancel` endpoint, merged 2026-08-23 and deployed the same day.
2. On 2026-08-30 a human commented "I dont see the cancel button, is it deployed even?" and the
   task re-queued at `todo` even though the PR was long merged.
3. Live verification confirmed the code was fully deployed *before* the complaint
   (`GET /api/version` reported a commit whose ancestry included the PR #108 merge commit, deployed
   ~45 minutes before the complaint) and the button/endpoint code was present verbatim in the served
   `status.html`/`Program.cs`.
4. The actual explanation: the Cancel button only renders next to an agent row when
   `status === 'Running' || status === 'Starting'` (`isActive` check in `status.html`). If every
   agent had already finished at the exact moment the human looked, the whole column renders empty
   for every row — genuinely indistinguishable, by eye, from "the feature doesn't exist."
5. No code change was needed. The task was reconciled straight to `testing` with a comment
   explaining the render condition and pointing at a live agent (this very session) that DID show
   the button at time of writing.

## Key Concepts

- **Conditional dashboard control**: a UI element whose visibility depends on transient live state
  (here: at least one agent actively running), not on whether the feature shipped.
- **Deploy-freshness check via `/api/version`**: comparing a live-reported `commitSha` against
  `git merge-base --is-ancestor <PR-merge-commit> <deployed-sha>` is a cheap, unambiguous way to
  prove a merged PR actually reached production — stronger than eyeballing file timestamps, and
  answers "is it deployed" precisely rather than "does it look deployed."

## Key Relations

- A "why don't I see X" complaint about an already-merged, already-deployed feature is NOT always a
  5g-class ("confirmed-live bug fixed on develop, deploy is stuck") situation — deploy can be
  completely current and the feature still be invisible at the moment of inspection, because the
  feature is deliberately conditional.
- Distinguishing the two requires (a) confirming deploy freshness independently of the visible
  symptom, then (b) reading the actual render condition in the shipped code, not just confirming
  the code exists.

## Implications for Jengo

When a "is this even deployed" complaint arrives on a task whose PR is already merged:
1. Check `/api/version` (or the repo's equivalent) and prove ancestry against the PR merge commit —
   don't stop at "the file has the right timestamp."
2. If deploy is confirmed current, read the actual UI/behavior condition gating the reported-missing
   element before assuming a regression. A `status === Running` / feature-flag / role-gate / empty-
   state condition can make a fully-working feature invisible at an arbitrary moment.
3. If the condition is confirmed correct-by-design, no code fix is warranted — explain the condition
   plainly in the ClickUp comment (in terms the reporter can re-check live) and route to `testing`
   rather than re-implementing.

## Connections to Existing Knowledge

- Complements `jengo-knowledge-private/knowledge/live-symptom-traces-to-stuck-deploy-pipeline-not-missing-code-869enmgj9.md`
  (the sibling case where deploy genuinely *was* stuck) — together they cover both branches of
  "already-merged PR, human still sees the bug live": deploy-is-stale vs. deploy-is-fine-but-
  condition-not-met.
- Same family as `jengo-knowledge-private/knowledge/review-merged-code-deliverable-with-human-gated-tail-routes-to-testing.md`
  (merged-PR routing table) — this is a concrete instance of the "if nothing remains, reconcile to
  testing" branch.

## Actionable Takeaways

- Don't reflexively treat "I don't see it" as evidence of a missing deploy. Verify deploy freshness
  first, then verify the feature's own visibility precondition, before writing any new code.
