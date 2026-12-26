---
title: Copy/wording sign-off gates merge first, don't hold at needs-input
source: task 3060 (a client Insights, JengoWork board 2), the owner direct comment 2026-09-09
type: pattern
date_integrated: 2026-09-09
tags: [design-decision-gate, needs-input, agent-prompt, a client-insights, human-signoff]
relevance_to_jengo: corrects a self-inflicted loop in the TODO-dispatch prompt's own
  DESIGN-DECISION GATE / CRITICAL CORRECTION logic for a common sub-case (a named-human
  copy/wording review on a low-risk, reversible content change)
---

# Copy/wording sign-off gates merge first, don't hold at needs-input

## Core Claims

1. The CRITICAL CORRECTION block in `Services/AgentCoordinator.cs` (added 2026-08-27)
   correctly identifies that a Done-when item naming a human ("someone should confirm
   with the owner") is a sign-off requirement, not a risk-sizing exercise an agent can
   resolve alone — and directs implementing a default, opening a PR, but leaving it
   **unmerged** pending that sign-off, with status `needs input`.
2. That rule over-generalizes for a narrower, very common sub-case: a named human
   reviewing **visible copy/wording** on an **additive, reversible, low-risk** content
   change (a banner, a footer notice, a label). The sign-off's entire *point* is to look
   at the live result — holding the PR unmerged makes that review impossible, since
   there is no live page to look at yet.
3. the owner's own correction (task 3060, verbatim): *"merge this pr and this kind of
   pr's always merge them because only then will it become visible for an external user
   like a third party/the owner (or anyone) to verify it on the test system. never let this kind of
   thing block the task from going to testing again."*

## Key Concepts

- **Gate before the action vs. gate after the action.** The PRE-IMPLEMENTATION HUMAN
  GO-AHEAD GATE CHECK and the licensing/content short-circuit both gate a risky or
  irreversible action *before* it happens (prod config changes, copyrighted content).
  This pattern is different: the action (shipping a footer notice) is cheap, additive,
  and trivially revisable after the fact. The "gate" here was never about permission to
  act — it was about wanting eyes on the result, and merging IS how you get eyes on it.
- **A test-system deploy is itself the review medium**, not a side effect to avoid until
  sign-off happens. Blocking the merge to "wait for approval" inverts the actual
  workflow: approval happens by looking at what's live, not by reading a PR diff.

## Implications for Jengo

- Distinguish, on any Done-when item naming a human reviewer:
  - **Go-ahead gate** (may an agent even do this?) — stays `needs input`, unchanged.
  - **Content/licensing blocker** (agent structurally cannot produce this) — stays
    `needs input` + `HUMAN_ONLY:`, unchanged.
  - **Copy/wording review on a reversible, additive change** — merge, deploy, move to
    `testing`. State the ask plainly in the ClickUp comment ("wording can still be
    revised after review") instead of gating the merge on it.
- `Services/AgentCoordinator.cs` (`BuildTodoTaskPrompt`) now has a "FURTHER CORRECTION
  (2026-09-09)" block right after the CRITICAL CORRECTION, encoding exactly this
  distinction — see commit `f3733a4` on `jengo-agi` develop.

## Connections to Existing Knowledge

- Directly corrects (narrows, does not replace)
  `knowledge/stalled-design-decision-gate-resolve-with-documented-default-749.md`'s
  CRITICAL CORRECTION section.
- Same family as the DESIGN-DECISION GATE WITH A REVERSIBLE DEFAULT block — this is a
  second axis of "how reversible/cheap is the default" reasoning, applied specifically
  to the merge-timing question rather than the pick-a-default question.

## Actionable Takeaways

- Before routing ANY named-human-sign-off task to `needs input` with an unmerged PR,
  ask: is the human's job to approve an ACTION, or to review a RESULT they can only see
  once it's live? If the latter, and the change is additive/reversible/low-risk: merge
  it, deploy it, move to `testing`.
