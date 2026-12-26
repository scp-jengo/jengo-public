---
title: JengoKnowledge substrate Phase 7 (task 4924) refined - "no new hard-coded profile" is proven by a before/after surface diff, behind the 4923 chain
source: JengoWork task 4924 (board 75), refinement session 2026-10-05
type: project
date_integrated: 2026-10-05
tags: [jengoknowledge, board-75, knowledge-substrate, task-4924, task-4923, refinement, cross-domain-validation]
relevance_to_jengo: whoever picks up 4924 after Phase 6 merges, and anyone refining a "prove the architecture has no duplicated X" ticket
---

# Core Claims

Refined 2026-10-05: value 21 / effort 13 / risk 25 / intent_confidence 72, status `refined`. The ticket was already well
formed; the work was making its two soft Done-when lines machine-checkable.

1. **"No value is stored twice" = counts before and after.** Facts, entities and relations of the scratch port-of-a client project
   project are counted before and after installing the three schemas and running enrichment with a scripted answerer. The
   only allowed growth is new facts that fill a gap. The check must be able to fail: the review step feeds it one deliberately
   duplicated fact and expects it to go red.
2. **"No new hard-coded profile table, endpoint or tool" = a surface diff.** Three snapshots are available without any new
   tooling: `/swagger/v1/swagger.json` paths (Swagger is on in Program.cs), the MCP `tools/list` names (`McpController`
   answers it; `tests/e2e_*.py` already call it), and `sqlite_master` table names of the scratch DB. Installing schemas
   through the generic Phase 2 API adds only rows, so all three snapshots must be identical.
3. **Hard predecessor chain is long and partly unrefined:** 4924 -> 4923 (Phase 6, still `backlog` on 2026-10-05) -> 4921 (enrichment)
   -> 4920 (resolver) -> 4919 + 4918 -> 4917 -> PR #43 (Phase 0 audit, unmerged). Phases 4918-4922 are `refined`; 4917 and 4923 are
   `backlog`. This is sequencing, not a `needs input` case.
4. **Reviewer identity gap.** The ticket says "the owner and the Trip Planner owner review the schemas" but no owner is named
   anywhere on board 75. Spec routes the review through the schema PR; naming the person is a the owner call if it matters.
5. **Fixture caveat.** a client project is entity 379, typed `jk:project`, no properties (audit finding 9); Phase 1 retypes it.
   Its 14 accommodations hold no price/capacity/hours/contact, so Tourism resolving mostly `missing` is the expected baseline.
   D3 (PoG as shared fixture) is a default the owner has not explicitly confirmed.

# Mechanics worth keeping

- The dispatch URL carries a share hash instead of the task number; `GET /api/v2/task/<hash>` returned a body that
  was not JSON. The numeric id (`/api/v2/task/4924`) works.
- Description cap: 2453 LF chars measured 2474 once CRLF-inflated (cap 2485). The first draft was 2474 LF = 2495 CRLF and
  failed the build script's assert before any PUT; the capture-first pattern (`BODY=$(python build.py) && [ -n "$BODY" ]`) kept
  the live task untouched. Measure with CRLF from the first draft.
- The PUT with description + value + effort + intent_confidence + risk did NOT auto-advance (response `backlog`); the explicit
  `{"status":"refined"}` PUT worked with no gate. Third confirmation of the 3054 finding.
- `clickup-refinement.md` is ~719 KB; Read needs offset/limit. Grep the `###` headings and read Phases 2.5-4 only.
- The jengo-knowledge-private working tree is shared and had other sessions' staged files; commit with explicit paths only.

# Connections to Existing Knowledge
- [[jengoknowledge-substrate-phase0-audit-4865-facts-unused-vocabulary-per-project-lou-chain-overlap]] (audit and decisions D1-D5)
- [[jengoknowledge-substrate-phase5-4922-refined-derived-files-are-the-real-generated-output-not-filetype-generated]] (same chain, same process lessons)
- [[jengoknowledge-headless-verify-recipe-plus-urls-env-var-gotcha-4397]] (scratch instance: `--urls`, `ConnectionStrings__Default`)
