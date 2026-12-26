---
id: refinement-feature-heavy-ticket-compression-first
tags: [clickup, refinement]
domain: refinement
---
# Feature-heavy refinement: compress-first, expand-after

**Discovered:** 2026-04-28 on task 869cpkxzt ([P5] White-Label & Custom Branding, Trip Planner list).

## Pattern

When the source ticket body is large (>3000 chars) AND lists multiple substantial sub-features (4+ parallel feature blocks, each with its own bullet list / code block / API surface), translate-first-trim-after blows the 1500–2485-char budget badly.

On 869cpkxzt the original body was 3856 chars across 5 sub-features (custom domain, full branding, white-label widget JS API, email templates, admin dashboard branding). First-draft refined description: 3647 chars. Six trim iterations were needed to land at 2460. Each pass cut 50–150 chars by removing redundant phrases, compressing bullets to single lines, and dropping over-specified acceptance criteria.

## Why translate-first fails

Each sub-feature naturally expands under the four required H2 sections (Frontend / Backend / Testing / Acceptance). 5 sub-features × 4 sections × ~150 chars each ≈ 3000 chars before any frame text — already over budget. The original body's enumerations (per pitfall #8 must be preserved) compound this.

## Compress-first protocol

For any ticket whose source body exceeds ~3000 chars OR enumerates ≥4 parallel feature blocks:

1. **Outline first.** List the H2 sections and write 1–2 lines per sub-feature, not 5–8.
2. **Target 1800 source chars** for the first draft, not 2400. Leaves headroom for the unavoidable expansions in pass 2.
3. **Compact list-of-paths form** for new files: `Models/{A,B,C,D}.cs` instead of four separate bullets.
4. **Compact endpoint form**: `POST /api/business/domain/{setup,ssl}` instead of two bullets.
5. **Combine adjacent migration columns** that share a type: `colors+fonts+email_branding jsonb`.
6. **One acceptance line per dimension**, not per sub-feature: tier-guard 200/403 covers all branding endpoints, not one criterion per endpoint.
7. **Drop process-evident acceptance items**: "tests green" is implicit if endpoint criteria pass.

## Counter-cases (don't compress these)

- Bug-fix tickets — they're already small.
- Tickets with one feature and a long PR-history quote — preserve the quote, not the prose around it.
- Tickets where the implementer needs the original code-block form (e.g. exact SQL, exact JSON schema) — keep one code block, compress the surrounding bullets.

## Cross-references

- Pitfall #8 in `clickup-refinement.md` (PUT replaces description — preserve enumerations).
- Pitfall #12 in `clickup-refinement.md` (CRLF round-trip — source budget 2485, not 2500).
