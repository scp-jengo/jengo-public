---
title: Description PUT needs the same live-status recheck discipline as the status PUT
source: task 869ej11zv (a client Insights refinement, 2026-08-14)
type: pattern
date_integrated: 2026-08-14
tags: [clickup-refinement, race-condition, stale-dispatch, agent-coordinator]
relevance_to_jengo: closes a gap in the FINAL RE-CHECK BEFORE PHASE 4 guidance that let a description PUT land after a stale-dispatch race, even though the guidance's own intent was to prevent exactly this class of write.
---

# Description PUT needs the same live-status recheck discipline as the status PUT

## Core Claims

1. The existing "FINAL RE-CHECK BEFORE PHASE 4" guidance in `BuildBacklogTaskPrompt` (AgentCoordinator.cs) only tells the agent to re-run the live-status GET immediately before the **status-changing PUT** ("Phase 4").
2. In a normal refinement pass, the description PUT happens earlier — right after Phase 2 (investigation) / Phase 3 (drafting) — and is itself fully destructive (pitfall #8: `PUT /task/{id}` with a `description` field fully replaces the body, no patch mode).
3. Dispatching an Explore sub-agent for codebase investigation is routine for any non-trivial backlog ticket and burns exactly the same wall-clock minutes the FINAL RE-CHECK note warns about (~5+ minutes) — so the race window that can move a task off `backlog` applies just as much before the description PUT as before the status PUT.
4. Because only the status PUT had an explicit recheck instruction, an agent could correctly avoid the status-regression harm (task at `todo`, don't move it back to `refined`) while having already committed the description-overwrite harm minutes earlier, with no recheck warning telling it to look first.

## Key Concepts

- **Live-status recheck**: re-running `GET /api/v2/task/{id}` immediately before any destructive write, not just once at session start.
- **Description PUT vs status PUT**: two independent destructive writes in the same refinement pass; each needs its own immediately-prior recheck, not one shared recheck at the end.
- **Stale-dispatch race** (skill pitfall #22): a task moves off `backlog` (by a human or another agent/process) between when this session's dispatch was queued/started and when it actually writes — orderindex on the current status vs. `refined`'s orderindex is the trigger, not comment presence.

## Architecture / Mechanism

Sequence that produced the near-miss on task 869ej11zv:
1. Phase 1 GET — status `backlog`, orderindex 0. Correct, safe to proceed.
2. Phase 2 — dispatched an Explore sub-agent to investigate a CSS regression across two repos/render-owners (`front-page.php` + `HomePage.tsx`), which took several minutes.
3. Phase 3 — drafted the refined description from the Explore agent's findings and issued the description PUT (name + description) **without re-checking live status first**.
4. Immediately after (before the status PUT), a live-status recheck — required by the *existing* FINAL RE-CHECK guidance ahead of the status PUT — revealed the task was now at `todo` (orderindex 6, past `refined`'s 2). Something else had already advanced it, with zero comment trail.
5. The status PUT was correctly withheld (per the LIVE-STATUS GUARD / pitfall #22: don't regress `todo` back to `refined`). But the description PUT had already fired in step 3, before any recheck existed to catch it.

In this instance the content written was accurate and lost no enumerated detail from the original body (pitfall #8's specific concern), so the practical damage was low — but the near-miss is structural: a differently-timed race, or a richer original description with slug/file lists, could have silently destroyed real content on a task someone else had already moved forward on.

## Implications for Jengo

- The recheck discipline must attach to **every PUT the refinement pass makes to the task**, not just the last one. Concretely: re-run the live-status GET immediately before the description PUT, and again immediately before the status PUT, treating each as its own checkpoint.
- If the recheck immediately before the description PUT shows orderindex >= `refined`, stop there — do not draft or send the description PUT at all, same LIVE-STATUS GUARD stop-and-exit logic as for the status PUT.
- If a description PUT has already fired before the race is discovered (this near-miss's actual sequence), do not compound it with a reflexive revert-PUT. Assess whether the written content preserved the original's substance (per pitfall #8) — if yes, leave it and post one transparent comment explaining what happened; a revert is itself another unreviewed write and only helps if the original enumeration was lost.

## Connections to Existing Knowledge

- `knowledge/refinement-hidden-duplicate-via-root-cause-and-phase4-recheck-gap.md` (skill pitfall #140) — the original FINAL RE-CHECK note this sharpens.
- `knowledge/backlog-dispatch-stale-race-recheck.md` / `knowledge/refinement-stale-dispatch-race-silent-no-comment-variant.md` (skill pitfall #22) — the no-comment stale-race pattern this instance re-confirms.
- `knowledge/refinement-put-replaces-original-description.md` (skill pitfall #8) — why the description PUT specifically is destructive.

## Actionable Takeaways

- `AgentCoordinator.cs`'s `BuildBacklogTaskPrompt` FINAL RE-CHECK block updated (2026-08-14) to explicitly cover the description PUT, not just the status PUT — see the harness-evolution log entry for the exact diff.
- Skill doc (`clickup-refinement.md`) should get the same addendum attached near pitfall #22/#140 on next edit pass, so a fresh read of the skill file (not just the prompt-injected text) also carries this.
