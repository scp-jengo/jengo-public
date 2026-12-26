---
title: A PR's own self-declared scope-exclusion audit claim can be factually wrong — verify against current code, not just against a downstream task
type: pattern
date_integrated: 2026-08-08
tags: [code-review, scope-check, deferral, audit-claim, llm-usage-tracking]
relevance_to_jengo: extends the existing DEFERRAL-TARGET CHECK review pattern to a case that check doesn't cover — the exclusion isn't deferred to a named downstream ClickUp task, it's justified by an audit note baked into the PR's own body/technical-notes that is simply incorrect about the current state of the codebase
---

# Self-declared scope-exclusion audit claim can be wrong

## Core Claim

The existing review protocol's DEFERRAL-TARGET CHECK handles the case where a PR defers part of
a requirement to a *named downstream task* — you fetch that task and verify its scope actually
covers the deferred sites. But there's a sibling failure mode: a PR (or the ClickUp task's own
"technical notes") can declare something "out of scope" based on an **audit claim about the
codebase's current state** ("X comes from a fixed template, no LLM call is involved") with no
downstream task at all. That claim is exactly as much a thing to falsify as a deferral target —
and it can be wrong even when written in good faith, because the auditor checked one code path
(the initial onboarding template) and generalized to a different, superficially-similar-sounding
code path (a live, already-AI-driven feature added days earlier) without re-checking it.

## What Happened

Task 869eej1z6 asked to log AI token/character usage for every AI call site, since none of it was
measured and a per-participant pricing model depends on it ("elke AI-actie... wordt gelogd").
The PR's technical notes carried an audit conclusion: *"Plan-generaties (plan-stap AI/plan-coach)"
uit de oorspronkelijke ticket bestaat niet — plannen komen uit een vast sjabloon
(`Seed.StandaardPlan`), geen LLM-aanroep; buiten scope.*

This is true for the *initial* plan (`Seed.StandaardPlan`, a hardcoded 5-step template used only
at onboarding). It is false for four other endpoints that already exist and already call the LLM
for real, live, reachable AI actions:
- `DeelnemerEndpoints.cs` `.../plan/genereer-toekomstig` (`llm.Vraag`) and `.../plan/coach-chat`
  (`llm.PlanCoachChat`) — wired to `ToekomstigPlanCoachSidebar.tsx`
- `PlanStapEndpoints.cs` `.../plan-stap/{weken}/meditaties/{index}/genereer` (`llm.Vraag`, writes
  a full meditation script — the same action type as the already-logged `/api/meditaties/schrijf`)
  and `.../plan-stap/{weken}/coach-chat` (`llm.PlanStapCoachChat`) — wired to `PlanStapPanel.tsx`
  / `PlanStapCoachSidebar.tsx`
- `CoachChatEndpoints.cs` `/api/meditaties/coach-chat` (`llm.CoachChat`) — a chat-based
  script-editing assistant, wired to `MeditatieCoachSidebar.tsx`, not even named in the task's own
  "AI-aanroeppunten" list

`git log` on the base branch showed the plan-stap AI features were added just two days before this
PR ("Categorie-aware plan-stap AI"), which is exactly the kind of gap a codebase-state audit claim
goes stale on within days.

## Detection Method

For any PR/task that declares part of the problem space "out of scope" with a factual claim about
the codebase ("X doesn't call an LLM", "Y is generated from a template", "Z is dead code"):
1. Grep for the actual mechanism the claim is about (here: every call site of `llm.Vraag` /
   `llm.<SomeChat>` across the whole backend, not just the files the PR touched).
2. For each call site the claim would exclude, check whether it's live and reachable — grep the
   frontend for the endpoint URL / API wrapper function name and confirm a page/component calls it
   unconditionally (not behind a disabled feature flag).
3. If the claim was written referencing one specific mechanism (a named seed/template method) but
   generalizes to a whole category ("plan generation"), check whether OTHER code paths in that same
   category use a genuinely different, already-AI-driven mechanism.

## Distinction from DEFERRAL-TARGET CHECK

DEFERRAL-TARGET CHECK verifies a *task reference* ("full X is task <ID>") actually covers the
deferred sites by reading that task's scope. This pattern has no task reference to check — the
audit claim is self-contained and asserted as fact about the current code. The verification step
is therefore a direct code/grep check against the live repo, not a ClickUp task fetch.

## Proportionality

Because this task's own Done-when item #2 ("Meditatiescript schrijven (AI) ... wordt gelogd")
literally covers one of the missed sites (the plan-stap meditation-script generator does the exact
same action as the already-logged one), and because the task's entire purpose (accurate AI cost
measurement for a pricing model) is defeated by silently uncounted, potentially high-volume chat
assistants, this was filed as CHANGES REQUESTED rather than an approve-with-follow-up note. The fix
is mechanical (reuse the existing `AiGebruikService.Log(...)` call already used 6x in the same PR),
which further favors requesting the fix now over deferring it to a separate task.

## Connections

- [[review-verify-deferral-target-actually-covers-deferred-sites]] (sibling pattern — task-reference
  deferral vs self-contained audit-claim deferral)
- [[review-orthogonal-deferred-decision-not-a-merge-gate]] (contrast: when a deferred item does NOT
  block merge because the diff doesn't depend on it — here the missing logging IS the task's own
  deliverable, so it does block)
