---
title: Task 3929 (MCP tools for Jengo Live Meeting) scoped as dependent on sibling task 3710, not a duplicate
source: JengoWork board 6, task 3929 refinement session
type: pattern
date_integrated: 2026-09-22
tags: [refinement, jengo-live-meeting, mcp, hard-predecessor, sibling-task-dedup]
relevance_to_jengo: reusable technique for refining a backlog task whose raw ask closely resembles an already-refined sibling ticket on the same repo
---

# Task 3929 refinement: overlapping sibling ticket resolved via HARD PREDECESSOR, not merge or duplicate

## Core Claims
1. Two JengoWork tasks on the same repo (jengo-live-meeting) can have overlapping titles/keywords
   ("API-key auth") while actually being different layers of the same feature — one securing
   the transport (task 3710: X-Api-Key for REST/WS, full browser-session parity), the other
   building a purpose-built client on top of it (task 3929: an MCP server exposing 5 named
   tools). Treating them as duplicates and merging scope, or refining 3929 as if it also had to
   build the auth layer, would both be wrong.
2. An Explore pass comparing the two tasks' actual content (not just titles) is what
   distinguishes "genuinely separate but dependent" from "duplicate" — 3710's Done-when never
   mentions MCP; 3929's ask needs *some* non-cookie auth to function but doesn't have to be the
   one that builds it.
3. A raw ask's own named external dependency ("Sluit aan op IAM OIDC client jengo-meeting") can
   already be satisfied in production — confirmed via `server.js:72` (`jengo-meeting` is already
   the hardcoded default `IAM_CLIENT_ID`) cross-checked independently against
   `jengo-registry-machine/SERVER_INFRASTRUCTURE.md`'s live OAuth2-client table and
   `PROJECT_MASTER_MAP.md`. Two independent sources (target repo's own docs +
   registry-machine's infra docs) corroborating the same fact is stronger evidence than either
   alone, and turned what looked like it might need a `needs input` decision into a one-line
   Technical note.

## Key Relations
- Sibling-ticket overlap on the same repo → diff the two Done-when lists before assuming
  duplicate scope, not just the titles.
- A cited external dependency (IAM client, third-party service) in a raw ask → check BOTH the
  target repo's own docs AND `jengo-registry-machine`'s infra docs before treating it as new
  provisioning work; the registry often already has the live-system answer.
- Genuine cross-task dependency (3929 needs the auth layer 3710 hasn't built yet) → HARD
  PREDECESSOR line in Done-when + refined status, not `needs input` (per this skill's own
  existing guidance on predecessor chains vs. the owner-judgment-call forks — this is a
  confirmation instance of that rule, not a new one).

## Implications for Jengo
When a backlog task's keywords echo an already-refined sibling on the same repo, spend one
Explore pass reading the sibling's actual Done-when/Technical-notes before drafting — it either
prevents scope duplication or (as here) supplies concrete building-block file:line references
the sibling's own investigation already surfaced (existing REST endpoints, WS handler locations),
cutting the amount of fresh exploration needed for the new task's own Technical notes.

## Connections to Existing Knowledge
- [[jengo-live-meeting-no-persistence-plus-tool-access-3710]] — the sibling task's
  own knowledge note; this note is the follow-up confirming how a second task on the same repo
  should relate to it.
- Reuses the refinement skill's existing "HARD PREDECESSORS ≠ needs input" rule
  (`refinement-selfcorrect-needs-input-vs-hard-predecessors-check-precedent-first.md`) — applied
  here to a same-repo sibling ticket rather than a numbered `[Category Stap N]` roadmap cluster.
- [[a client-insights-mcp-server-already-exists-3923]] documents the same day's cross-repo
  "build an MCP server for X" epic (SEO God 3921, a client Insights 3923, Lango 3927, this task)
  and its 3-step precheck (grep the repo, check git log for prior churn, live-probe the claimed
  endpoint) before drafting a from-scratch spec. jengo-live-meeting is the NEGATIVE-result data
  point in that same epic: the precheck genuinely found nothing (no MCP references anywhere, no
  `@modelcontextprotocol/sdk` dependency, no git history) — confirming the precheck is worth
  running every time rather than only when a hit is likely, since the answer differs per repo.

## Actionable Takeaways
- Before refining any task whose title overlaps an existing refined/todo ticket on the same
  repo, grep JengoWork for siblings and read their Done-when in full, not just the title.
- Before routing an ask's named external dependency to `needs input`, check
  `jengo-registry-machine` (SERVER_INFRASTRUCTURE.md, PROJECT_MASTER_MAP.md) — it frequently
  already documents whether that dependency is live.
