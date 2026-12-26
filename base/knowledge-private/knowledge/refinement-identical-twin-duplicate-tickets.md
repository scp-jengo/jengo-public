---
title: Identical-twin duplicate backlog tickets — pre-refinement scan and Audit gating
source: Task 869cpkhqp refinement (2026-04-28) — Trip Planner [MUST] Multi-tenant
type: pattern
date_integrated: 2026-04-28
tags: [clickup-refinement, duplicate-tickets, bulk-import, audit-line, acceptance-criteria]
relevance_to_jengo: Bulk-imported backlogs can contain identical-twin tickets (same title, same body, different IDs). Without a pre-refinement scan, the orchestrator refines and ships both, producing two parallel PRs of the same feature that collide at merge.
---

# Identical-twin duplicate backlog tickets

## Core Claim
When a backlog list has been bulk-imported (e.g. from a planning tool, AI-generated PRD, or duplicate spreadsheet rows), two tickets can land with the **same title and bit-for-bit identical body** but different IDs. Both sit at `backlog`. The orchestrator picks them up independently. Each refinement burns ~5–8k tokens; each implementation burns ~30–80k tokens; and both PRs collide at merge time. Detection is cheap if you scan the list before refining; the cost compounds badly if you don't.

## Concrete Case (2026-04-28)
- List `Trip Planner` (`901216720116`), 56 tasks, all `backlog`.
- `869cpkj4x` `[MUST] Multi-tenant Architecture & Site Management` — refined earlier in the day; refined body did NOT mention the twin.
- `869cpkhqp` `[MUST] Multi-tenant Architecture & Site Management` — refined this session. Title byte-equal. Original body byte-equal. Both at `backlog`. The orchestrator was about to refine the second copy without any cross-reference.
- Detected mid-refinement by listing all tasks in the list and noticing two identical names.

## The Refinement Rule
Before writing the refined description on any backlog ticket from a bulk-imported list (typical signal: `task_count` ≥ 30 with all-backlog status):

1. **Scan the list for identical titles.** One call:
   ```bash
   curl -H "Authorization: $API_KEY" \
     "https://api.clickup.com/api/v2/list/$LIST_ID/task?team_id=9012956001&include_closed=true" \
   | node -e 'const r=JSON.parse(require("fs").readFileSync(0,"utf8")); const m={}; (r.tasks||[]).forEach(t=>{(m[t.name]=m[t.name]||[]).push(t.id+"/"+t.status.status)}); for(const n in m){if(m[n].length>1)console.log(n,"=>",m[n].join(", "))}'
   ```
2. **If a twin is found at `backlog`:**
   - Add an explicit `Audit:` clause in the lead paragraph of the refined description naming the twin ID and recommending close-as-duplicate before merge.
   - Add `[ ] {twin-id} closed as duplicate` as a hard Acceptance Criterion. This blocks the second implementation from landing even if it gets refined separately.
3. **Compare the bodies before declaring "duplicate".** Same title with diverged bodies = scope split (not duplicate); same title and same body = true duplicate. Use `description` length + first 200 chars as a quick check; if those match, it's the same ticket.
4. **Do not auto-close the twin.** That decision is the owner's. The agent's job is to make the duplication visible to anyone reading the refined body and to gate the merge — not to delete tickets.
5. **Refine both consistently.** When the orchestrator picks up the twin in a future cycle, its refined body should match this one nearly verbatim so neither implementation diverges before the close decision.

## What the Refined Body Should Say
Lead paragraph format (from the 869cpkhqp refinement):

> *"... Predecessor `{setup-id}` merges first. Audit: `{twin-id}` is identical — close as dup. `{extension-id}` later extends to {scope}; this ships {narrower scope} only. ..."*

Acceptance Criteria addition:

> `- [ ] {twin-id} closed as duplicate`

That's the entire encoding. Three short fragments that any implementer reads before they start.

## Why This Matters
Without the scan, two parallel branches get cut against the same files (e.g. `backend/Models/Site.cs`, `backend/Controllers/AuthController.cs`). PRs land at different times; the second one fails to merge cleanly; the implementer either rebases blindly (losing review work) or re-implements (wasting hours). Worst case: both merge and the system has duplicate route registrations.

The scan is one curl call. The cost of skipping it scales with team size and PR throughput.

## Connections to Existing Knowledge
- `refinement-greenfield-list-no-repo.md` — same Trip Planner list, same session; covers the no-repo-yet half. This doc covers the duplicate-twin half. Together they describe the full hazard surface of bulk-imported greenfield backlogs.
- `refinement-verify-ticket-counts.md` — adjacent: ticket says "16 files" but only 14 match. Same mental model: trust nothing in the ticket without a list-level cross-check.
- `refinement-orchestration-context-vs-task-body-vs-repo.md` — three sources of truth pattern; this adds a fourth source (sibling tickets in the same list).
- Skill: `clickup-refinement.md` — Phase 1.5 candidate (between list-resolution and Explore): "Twin scan" + "Predecessor + extension scan".

## Actionable Takeaways
1. Add a "Phase 1.5 — Twin scan" step to `clickup-refinement.md` between the list-to-repo resolution and the codebase Explore.
2. Add a Common Pitfall entry: "Identical-twin duplicate tickets — scan the list before refining; flag in the description; gate as acceptance criterion."
3. If the orchestrator's next refinement of `869cpkj4x` doesn't cite `869cpkhqp` as a twin, the rule has been ignored — watch for that.
