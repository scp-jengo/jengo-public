---
title: A task's own "needs external data source/decision" premise can go stale within hours when a same-day sibling task ships the missing capability
source: Task 577 (JengoWork board 5, SEO God) refinement session, 2026-08-21
type: pattern
date_integrated: 2026-08-21
tags: [jengo-agi, clickup-refinement, seo-god, ai-visibility, reddit, keyword-research, stale-premise]
relevance_to_jengo: prevents an agent from routing a task to needs-input (a wasted
  human-review cycle) purely because the task's OWN description says something is
  blocked, without re-verifying that claim against the current codebase
---

# Stale "needs external decision" premise vs. a same-day sibling that already shipped it

## Core Claims

1. Task 577 ("AI Visibility: forum-harvested prompt research") was filed by Jengo
   itself, same day, as a deferred-scope follow-up to task 562's PR #674. Its own
   description said plainly: "no forum-scraping API/credentials or keyword-tool
   question-data integration exists in this codebase or vault. Needs a data-source
   decision... before this is buildable."
2. That claim was true at the moment 577 was filed. It went stale within the same
   session-cluster: a different sibling task (570, "Supporting Content Planner")
   was ALSO refined and implemented that same day, and its PR shipped exactly this
   capability — `TopicResearchService.GatherRedditAsync` hits Reddit's public
   `reddit.com/search.json` endpoint directly (descriptive User-Agent header, no
   API key), `GatherSerpAsync` reuses the already-wired `Hazina.Tools.Services.WebSearch`
   DuckDuckGo provider (no key), and a GPT-4o-mini call grounds PAA-style questions
   in that real gathered context. `frontend/TopicResearchPlanner.tsx` even already
   has the exact "tagged by source, badge in UI" convention 577 was asking for.
3. Had this refinement session trusted 577's own "why deferred" prose at face value,
   the correct action per the skill's own decision tree would have been `needs input`
   (external data-source decision required) — legitimizing a real credential/cost
   ask to the owner for a capability the codebase already has, keyless, for free.
4. The correction only surfaced because the refinement dispatched an Explore
   sub-agent that was told to search the WHOLE repo for "reddit", "keyword tool",
   "PAA" etc., not just read the two files the task named — a narrower investigation
   scoped only to `AiVisibilityService`/`AiVisibilityPage.tsx` would have missed
   `TopicResearchService.cs` entirely, since it lives in a different feature area.

## Key Concepts

- **Premise staleness window**: not "this task is old and the world changed" (the
  usual re-check trigger), but "this task's own stated reason for being blocked can
  be falsified by a *sibling task refined/shipped in the same session cluster*,
  sometimes literally the same hour." The two tasks (577, 578) were filed together
  by the same PR-review comment; 570 was an unrelated concurrent thread that happened
  to solve 577's blocker as a side effect of its own unrelated feature.
- **Same-board sibling check**: before accepting any backlog task's own "why this
  can't be built" reasoning, grep the SAME repo (not just the two files the task
  names) for the missing capability, and check whether a recently-merged/refined
  sibling task on the same board solved an adjacent problem that transfers.

## Implications for Jengo

- The refinement skill's Phase-2 investigation should never be scoped only to the
  files a stale/deferred task names as blocking. A broad whole-repo grep for the
  blocking capability (API name, provider name, "reddit", "keyword", "scrape", etc.)
  is cheap and can flip a `needs input` into a normal buildable `refined` spec.
- When a task was filed by Jengo itself (not a human), treat its own "why deferred"
  reasoning as a snapshot at filing time, not a standing fact — it was written by
  the same kind of session that might have shipped the missing piece minutes later
  in a sibling task.
- This is a NEW branch worth folding into the refinement skill's decision tree,
  adjacent to but distinct from the existing "diagnostic fork" and "intentional
  re-scope" branches: **stale self-authored premise, invalidated by a same-day
  sibling** — resolution is to rewrite the spec around the now-buildable reality
  and move to `refined`, not `needs input`, citing the sibling task/file that
  proves it's buildable.

## Connections to Existing Knowledge

- [[seo-god-websearch-package-no-paa-field-llm-grounded-fallback]] — the actual
  reusable pattern (task 570) that invalidated 577's premise.
- [[backlog-prompt-missing-vault-key-routing-jengowork-task578]] — same-day sibling
  refinement session (578), different bug class, same board/cluster.

## Actionable Takeaways

- Refined task 577's description around the transplant-don't-research-new-API
  reality; moved to `refined` (not `needs input`) with a plain-language comment
  explaining the premise correction.
- Future refinement of any task whose blocker is "no X exists in this
  codebase/vault" should include a whole-repo grep for X before accepting the
  claim, not just re-read the two files the task names.
