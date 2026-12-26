---
title: Phase 2.6 budget skeleton needs asymmetric per-section allocation for FE-heavy SDK/widget tasks
source: Trip Planner refinement of 869cpkj6x ([SHOULD] JavaScript Embed SDK)
type: refinement-protocol-gap
date_integrated: 2026-05-01
tags: [clickup-refinement, budget-skeleton, frontend-heavy, sdk, widget, trim-spiral]
relevance_to_jengo: clickup-refinement skill currently overspends FE budget on SDK/widget tasks, burning 10+ trim passes per refinement
---

# Phase 2.6 budget skeleton needs asymmetric per-section allocation for FE-heavy SDK/widget tasks

## Core Claims

1. The Phase 2.6 skeleton in `clickup-refinement.md` assumes the FE+BE+Test combined remaining budget divides into roughly equal thirds (`/3 for per-section cap`).
2. For SaaS internal projects, this is approximately true on full-stack feature tasks (one entity + one set of endpoints + one UI screen).
3. For SDK / standalone-widget / FE-tooling / docs-heavy tasks, the FE section legitimately consumes 60–75% of the remaining budget; BE is "no schema, one CORS line"; Test is one config file plus a small `.github/workflows/` block.
4. Applying the `/3` heuristic to such tasks under-budgets FE and over-budgets BE+Test, which is what triggers the 10+ trim-pass spiral that pitfalls #5–#7 in the comment-preservation knowledge doc warn about.

## Key Concepts

- **Symmetric budget heuristic:** `(2485 - fixed_cost) / 3` for FE/BE/Test caps. Assumed by current Phase 2.6.
- **Asymmetric task class:** tasks where one section legitimately needs ≥60% of the remaining budget. SDKs, widget extensions, build-tooling overhauls, docs/migration tasks all fall here.
- **FE-density signal:** the refined body's FE section names ≥4 of {vite config swap, second build config, tsconfig flip, type re-export module, types extension, entry-point refactor, npm scripts, demo HTML, migration doc, ≥2 framework demo dirs}.
- **BE-density signal:** the refined body's BE section names ≥3 of {entity, DbContext add, migration, endpoint group, DTO, validation block, auth gating}.

## Key Relations

- comment-preserve fires correctly → original ticket enumerations evicted from budget
- skeleton applied with `/3` → FE allocated ~580 chars when it actually needs ~900
- author writes FE at natural density → first draft 1.5–2.0× over the per-section cap
- repeated trim passes shave parentheticals, file/line refs, behavior detail one at a time
- final body still spec-correct but trim passes consumed 8–14 LLM round-trips

## Architecture / Mechanism

The trim-pass spiral works like this:

1. Comment-preserve fires (source body has fenced code + ≥3 enumerations) → original goes to a comment
2. Refinement author drafts FE/BE/Test at natural density
3. First measure: source ~3000–4000 chars vs 2485 cap
4. Each trim pass shaves ~100–150 chars by stripping inline detail
5. After ~10 passes the body reaches ~2700, then progress slows because remaining content is genuinely informational
6. Author resorts to dropping behavior parentheticals and folding multi-line specs into single sentences
7. Final body lands at ~2470 source, ~2490 round-trip — within budget but information density is at the edge of clarity

Concrete example from 869cpkj6x:
- P=1, E=0, B=8 → fixed_cost = 180+70+0+140+360 = 750
- Remaining = 2485-750 = 1735
- Symmetric per-section = 578
- Final FE landed at ~870 chars (50% over symmetric cap)
- Final BE landed at ~210 chars (64% under symmetric cap)
- Final Test landed at ~580 chars (≈ at symmetric cap)
- Total 1660, slightly under remaining budget — but skewed 52/13/35 instead of 33/33/33

If the skeleton had predicted FE-heavy and allocated 60/15/25 instead of 33/33/33, the first draft would have aimed for FE≈1040, BE≈260, Test≈430 — much closer to natural density, and only 2–3 trim passes instead of 14.

## Implications for Jengo

`clickup-refinement.md` Phase 2.6 needs a "task class" branch BEFORE applying the skeleton:

- **Full-stack feature** (entity ≥1 AND endpoint group AND new UI route): symmetric `/3` per section
- **SDK / widget / FE-tooling** (no entity, FE names ≥4 dense artifacts, BE is CORS-only or "None"): allocate FE 60%, BE 10–15%, Test 25–30%
- **BE-only / migration / data** (entity ≥2, no UI changes): allocate BE 60%, FE 10% (often "None"), Test 30%
- **Docs / migration-guide / config**: allocate FE 30% (mostly file additions), BE 10%, Test 60% (validation tests)

Detect class from Phase 2 codebase analysis output:
- Codebase analysis says "no new endpoints, no schema" → SDK/FE-tooling class
- Phase 2 analysis names ≥2 entities and ≥4 endpoints → full-stack class
- Title contains "SDK", "widget", "embed", "bundle", "CDN", "TypeScript definitions" → SDK class

## Connections to Existing Knowledge

- `knowledge/refinement-comment-preservation-as-default.md` — comment-preserve evicts original enumerations but doesn't fix per-section asymmetry; this doc extends that play
- `knowledge/refinement-architectural-reframe-when-spec-mismatches-codebase.md` — adds +150 surcharge to fixed_cost; orthogonal concern
- `knowledge/refinement-clickup-crlf-normalization.md` — CRLF inflates round-trip; total budget cap stays 2485 source

## Actionable Takeaways

1. Add a "Task class detection" mini-step to Phase 2.6 before computing per-section caps
2. Add an explicit "asymmetric allocation" table to the skill doc for the four task classes above
3. When refining an SDK/widget task: budget FE at 60% from the start, don't wait for trim passes to discover it
4. Track the trim-pass count in reflection logs as a refinement-quality metric — >5 passes = budget skeleton mis-applied

## Knowledge Graph Additions

- node: `Phase-2.6-asymmetric-budget` → edge `refines` → `clickup-refinement-skill`
- node: `task-class-SDK` → edge `triggers` → `FE-60-budget-allocation`
- node: `task-class-full-stack` → edge `triggers` → `symmetric-budget-allocation`
