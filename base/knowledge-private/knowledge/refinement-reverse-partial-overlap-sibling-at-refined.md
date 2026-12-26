---
title: Refinement — reverse partial-overlap (new ticket subset; sibling at `refined`)
source: Task 869cpkj7c refinement (Trip Planner [COULD] White-Label Branding, 2026-05-01)
type: pattern
date_integrated: 2026-05-01
tags: [clickup-refinement, sibling-tickets, scope-control, audit-clause, trip-planner, hard-predecessor]
relevance_to_jengo: Distinguishes the "new ticket is the SMALLER scope" partial-overlap case from pitfall #14 (where new ticket is the superset). Adds the case where the sibling has not yet reached `review` — it is still at `refined` but heading there. The gate is the sibling's eventual merge, and the refined body is scoped to net-new bullets only.
---

# Refinement — reverse partial-overlap (subset ticket; sibling at `refined`)

## Core Claim

The partial-overlap family now has FOUR distinct cases:

| Case | Both at | Body relation | Right play |
|---|---|---|---|
| **Identical twin** (pitfall #10) | both `backlog` | byte-equal | `Audit: <id> identical — close as dup` + AC bullet |
| **Primitive wrapping** (`refinement-sibling-pr-primitive-wrapping.md`) | one open PR | single-item vs multi-item | reference signature, gate on predecessor PR |
| **Partial-overlap superset** (pitfall #14) | sibling `review`/`testing`/`done`, new `backlog` | new ⊃ sibling | `Audit:` + scope new to net-new sections, gate sibling |
| **Reverse partial-overlap (THIS doc)** | sibling `refined`, new `backlog` | new ⊂ sibling (with small unique extras) | `Audit:` + scope new to genuinely-novel bullets, gate sibling |

## Concrete Case

Task `869cpkj7c [COULD] White-Label Branding` in Trip Planner list `901216720116`. Body listed 5 features (custom logo upload, custom domain, "Powered by" customization, custom loading animations, custom sounds/notifications), `BrandingSettings` table, CDN/SSL backend, three-tier pricing.

List scan surfaced a sibling at `refined`:

- `869cpkxzt [P5] White-Label & Custom Branding` — comprehensive Enterprise spec covering logo, custom domain, SSL, "Powered by", `BrandingSettings`, tier guard. Status: `refined` (queued, not yet shipping).

Bullet-by-bullet comparison: 3 of 5 features in the COULD ticket are already fully specced in the P5 sibling. Only **custom loading animations** and **custom sounds/notifications** are genuinely novel.

If silent: refining the COULD ticket as a complete white-label spec produces a duplicate of the P5 sibling — two parallel migrations on `branding_settings`, two `/api/business/branding` endpoints, two front-end branding readers. The orchestrator would dispatch both and the second to merge would conflict on every file.

## The Refinement Play

1. **Audit clause in lead paragraph:** `Per preserved comment: sibling <id> (refined) already covers <bullet/bullet/bullet>. Scope: NET-NEW only — <unique-bullet-1> + <unique-bullet-2>.`
2. **HARD PREDECESSOR includes the sibling, even though it's at `refined`, not `review`.** The gate isn't "merged-pending-CI"; it's "merge whenever 869cpkxzt ships." The new ticket's migration extends a column that doesn't exist yet (sibling creates `BrandingSettings`); the new ticket's hook reads `<meta name="brand-*">` tags whose reader is wired by the sibling.
3. **Comment-preserve the original body.** The original enumerates 5 features + tier policy + test plan. Without preservation, the audit clause referencing "the original 3 features" loses its anchor.
4. **Per-section scope:** Frontend/Backend specs describe ONLY the genuinely-novel bullets — never re-spec the sibling's coverage. Reference the sibling's artifacts (entity, endpoint, reader) by their post-merge paths.
5. **Acceptance Criterion:** `[ ] No overlap with <id> diff` — forces the implementer to read the merged sibling's PR before opening their own and to verify zero file-level overlap.

## Detection Signals

- New ticket lists 4+ features and the title contains a generic concept (e.g., "Branding", "Dashboard", "Auth").
- List scan finds a sibling whose title contains the SAME concept with a richer/explicit modifier (e.g., `White-Label & Custom Branding` vs `White-Label Branding`).
- Sibling status is `refined` — not yet `review` (different from pitfall #14, which requires sibling at `review`+).
- Sibling description is significantly longer (≥1.5×) than the new ticket's, with explicit file paths and DB schema, while the new ticket is feature-bullet form.
- 50%+ of the new ticket's bullets are subsumed by the sibling's spec.

## Distinguishing from Pitfall #14 (superset case)

| | Pitfall #14 (superset) | This doc (reverse / subset) |
|---|---|---|
| New ticket size | superset (more sections than sibling) | subset (fewer sections than sibling) |
| Sibling status | `review` / `testing` / `done` | `refined` |
| Implementer risk | re-implement the sibling's subset | re-implement most of the sibling |
| Net-new fraction | majority of new ticket | minority of new ticket (~10-40%) |
| AC checkbox | `[ ] <id> scope reconciled — net-new only` | `[ ] No overlap with <id> diff` |

## Why This Matters for Jengo

- **Catches the "small ticket hides duplication" failure mode.** A short feature-list ticket looks innocuous; without a sibling scan, the implementer ships ~80% redundant code that conflicts with the sibling's PR on every file.
- **Honors the sibling's higher-resolution spec.** The sibling at `refined` was already analyzed against the codebase by an earlier refinement session. Re-analyzing the same surface from a less-detailed ticket wastes tokens and risks divergent decisions (e.g., choosing different MIME-type validation rules).
- **Forces the new ticket to find genuine novelty or close as duplicate.** If the bullet-by-bullet comparison shows zero net-new, the right move is to close the new ticket with `Audit: fully covered by <id>` and skip refinement entirely. The pattern document gives that exit explicitly.

## Connections to Existing Knowledge

- `refinement-partial-overlap-sibling-at-advanced-status.md` (pitfall #14) — superset case at advanced status. This doc is the mirror.
- `refinement-identical-twin-duplicate-tickets.md` (pitfall #10) — full duplicate at backlog. Reverse-overlap is partial duplicate where one sibling is ahead in pipeline.
- `refinement-greenfield-stacked-predecessors.md` (pitfall #13) — gate-don't-scope-in. Same gating instinct, different topology (predecessor is foundational vs sibling is parallel-richer).
- `refinement-comment-preservation-as-default.md` — preservation trigger #2 (3+ enumerations) almost always fires on these tickets, so preserve early.

## Actionable Takeaways

- Extend `clickup-refinement.md` with pitfall #15 covering this case so future agents catch sibling-at-`refined` overlaps automatically.
- The same-list scan from pitfall #10 covers detection — title-substring match where sibling status ∈ {`refined`, `review`, `testing`, `done`}, then bullet-comparison decides between pitfall #14 (superset) and this doc (reverse).
- If net-new fraction < 15%, recommend closing as duplicate rather than scope-reconciling — refining a 1-bullet ticket isn't worth a separate PR.

## Knowledge Graph Additions

- Node: `reverse-partial-overlap` — refinement subtype where new ticket is subset of sibling.
- Edge: `reverse-partial-overlap` — `gates-on` → sibling at `refined`.
- Edge: `reverse-partial-overlap` — `mirror-of` → `partial-overlap-superset` (pitfall #14).
- Edge: `reverse-partial-overlap` — `triggers` → comment-preservation, audit-clause-in-lead, hard-predecessor-block.
