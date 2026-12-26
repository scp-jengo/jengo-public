---
title: Comment-preservation pattern as default for code-block-heavy refinement tickets
source: Task 869cpkxxr refinement (2026-04-28) — Trip Planner Smart Suggestions
type: pattern
date_integrated: 2026-04-28
tags: [clickup-refinement, char-budget, enumeration-preservation, pitfall-8, ai-generated-prd]
relevance_to_jengo: When a ticket body contains code blocks and structured enumerations, the implementation-ready refined description routinely overflows the 1500-2500 char target. Pitfall #8 documents posting the original as a comment first as a fallback, but in practice this should be the default play, not the fallback.
---

# Comment-preservation pattern as default for code-block-heavy refinement tickets

## Core Claim
ClickUp's `PUT /api/v2/task/{id}` with a `description` body fully replaces the existing description. There is no patch/append. Skill pitfall #8 documents this and offers two responses: (a) re-include enumerations verbatim in the refined body, or (b) post the original as a comment first, then PUT a trimmed refined description.

For tickets that originate from AI-generated PRDs (common in bulk-imported lists like Trip Planner), option (a) routinely overflows the 2500-char ceiling because the original already contains 3+ structured enumerations: SQL DDL block, TypeScript interface, route list, category bullets. Option (b) is the right default for this class — not a fallback.

## Concrete Case (2026-04-28)
- Ticket `869cpkxxr` `[P2] Smart Trip Suggestions & Popular Destinations`. Original body 2150 chars containing:
  - `interface Suggestion {...}` TS block
  - `CREATE TABLE Destinations` + `CREATE TABLE SearchTrends` SQL
  - 6 category bullets with emoji
  - 4 API route bullets
  - Frontend test list
- Implementation-ready refined draft (with all paths, click-handler contract, route signatures, season month mapping, AC) landed at ~3300 chars. Six successive trim passes only got it to 2750.
- Posted original body verbatim as ClickUp comment (`POST /api/v2/task/869cpkxxr/comment`, ~2200-byte payload). HTTP 200, comment id `90120213928040` returned.
- Trimmed refined body could now drop the TS interface fields, the SQL columns, and the category enumeration with phrases like `per preserved SQL` / `per preserved categories`. Final refined body 2492 chars, fits the 1500-2500 target with 8 chars of margin (and CRLF normalization headroom per `refinement-clickup-crlf-normalization.md`).
- Status flipped to `refined`. Original enumerations remain on-task as a sibling comment, accessible to the implementer at the same URL.

## When to Default to Comment-Preservation
Predict the refined body length before writing. If ALL three signals fire, post-as-comment FIRST:

1. **Original body has fenced code or fenced SQL.** ` ```typescript ` or ` ```sql ` blocks survive the PUT only if you copy them verbatim — and each block is 200-400 chars.
2. **Three or more structured enumerations.** Category lists, route lists, schema fields, test lists. Each enumeration costs ~100-200 chars to preserve verbatim.
3. **Predicted refined draft > 2400 chars.** Use a quick mental tally: lead paragraph ~200, four sections × ~500-700 = ~2000-2800. If you're already over 2400 in your head before writing, comment-preserve.

## How to Execute
```bash
# 1. Build the comment body — preserve original verbatim with a single header line
node -e "
  const fs=require('fs');
  const orig=JSON.parse(fs.readFileSync('C:/tmp/{id}_task.json','utf8')).description||'';
  const body='**Original ticket body preserved (refinement replaced description):**\n\n---\n\n'+orig;
  fs.writeFileSync('C:/tmp/{id}_orig_comment.json', JSON.stringify({comment_text: body, notify_all: false}));
"

# 2. POST the comment first
curl -s -X POST -H "Authorization: $API_KEY" -H "Content-Type: application/json" \
  --data-binary "@/c/tmp/{id}_orig_comment.json" \
  "https://api.clickup.com/api/v2/task/{id}/comment?team_id=9012956001"

# 3. THEN write the refined body referencing 'per preserved X' for dropped enumerations
# 4. Standard PUT description + PUT status as in Phase 4 of the skill
```

## What "per preserved X" means in the refined body
The refined body should reference the comment for any enumeration it drops. Examples that worked on `869cpkxxr`:

- `Models/Destination.cs + Models/SearchTrend.cs per preserved SQL` (drops the CREATE TABLE blocks)
- `Theme union of the 6 categories` or `Theme per preserved categories` (drops the bullet list with emoji)
- `Models per preserved SQL (Guid PKs; trend composite PK Destination+Week)` — preserves the structurally-critical detail (composite PK) while pointing to the full schema

This pattern keeps the refined body terse without losing the implementer's reference material.

## Why Pitfall #8 Should Be Promoted to Default
The skill currently treats option (a) as primary ("copy enumerations verbatim into the refined body BEFORE PUTting") and option (b) as fallback ("If preservation forces overflow, post the original as a comment first"). For AI-generated PRD tickets — which is most of the bulk-imported Trip Planner list — option (a) cannot satisfy the 1500-2500 target without dropping enumerations anyway. Defaulting to option (b) skips the trim-loop and lands cleaner the first time.

Recommended skill edit (next time the file is touched): in Phase 3, before the char-budget rule, add a "Phase 3.5 — Comment-preserve trigger" step that names the three signals above and links to this doc.

## Connections
- `clickup-refinement.md` pitfall #8 — original documentation; this doc promotes it from fallback to default for a specific class.
- `refinement-put-replaces-original-description.md` — the underlying ClickUp behavior this pattern works around.
- `refinement-clickup-crlf-normalization.md` — adjacent: the 2492-char refined body has 8-char margin which absorbs CRLF expansion (~12 lines × 1 = 12 chars, so still slight risk; 2485 source is safer per that doc).
- `refinement-identical-twin-duplicate-tickets.md` — same Trip Planner list; the bulk-import character of the list is what makes pitfall #8 hit so often here.

## Actionable Takeaways
1. Add Phase 3.5 to `clickup-refinement.md` naming the three-signal trigger for comment-preservation as default.
2. Tighten the char-budget rule to 1500-2485 (CRLF headroom) in the same edit.
3. Track adoption: if the next 5 Trip Planner refinements all use comment-preserve when the trigger fires, the rule has stuck.

## Adoption Log

| Date | Task | Trigger fired? | Comment-preserve from start? | Trim passes burned | Outcome |
|---|---|---|---|---|---|
| 2026-04-28 | 869cpkxxr ([P2] Smart Trip Suggestions) | yes | no — written then preserved on overflow | 6 | refined, 2492 chars |
| 2026-04-30 | 869cpkxx5 ([P1] User Authentication System) | yes (SQL block + 4 enumerations + greenfield + predecessors) | no — wrote 4592-char draft first, comment-preserved at pass 6 | 8 | refined, 2473 chars |
| 2026-04-30 | 869cpkj7v ([COULD] A/B Testing & Experiments) | yes (signals 2+3) | **yes — fired comment-preserve BEFORE drafting** | **~13** | refined, 2481 chars |

**Pattern update (2026-04-30 after 869cpkj7v)**: the prediction step landed — comment-preserve fired before the first draft. But trim passes went UP (~13 vs 6 and 8). Why: comment-preservation evicts the original ticket enumerations, but the *replacement* content (HARD PREDECESSORS gate + entity schema enumeration for `Experiment`/`ExperimentVariant`/`ExperimentAssignment`) on a 4-predecessor greenfield task is itself ~670 chars of fixed structural cost (lead 200 + predecessor block 310 + entity schema 360). With four H2 sections still budgeted at ~500 each, the math is 670 + 2000 = 2670, structurally over before any prose lands.

**Refined heuristic — Comment-preserve is necessary but not sufficient for 4+ predecessor greenfield.** When the predicted refined body must include a HARD PREDECESSORS block listing ≥3 IDs AND ≥3 new EF/TS entities, BUDGET the structural skeleton before writing prose:

```
lead paragraph              ~180  (1 sentence + repo + "per preserved comment")
HARD PREDECESSORS block     ~280  (≤3 IDs × ~70 + closing line)
backend entity schema       ~340  (3 entities × ~110 inline)
4 H2 headers + list bullets ~140  (formatting overhead)
acceptance bullets (8)      ~360  (8 × ~45)
                          ------
fixed structural cost       ~1300
remaining for FE+BE+test     ~1180  (≈ 390 each)
```

If FE/BE/test sections each exceed ~400 chars, trim immediately — don't wait for total length check. Drop URL examples, drop optional dependency notes, drop H2 sub-bullets. Inline the entire backend section as one paragraph.

Add to the predicted-trigger heuristic for next session: **greenfield foundation tasks (no preceding code) need to enumerate models + endpoints + dependencies + predecessor IDs simultaneously, which alone consumes ~1800 chars before any prose**. Auth/setup/infra-class tickets in fresh repos = automatic comment-preserve. **Plus**: if predecessor count ≥3, write the FE/BE/Test sections under a hard 400-char each cap from the start.
