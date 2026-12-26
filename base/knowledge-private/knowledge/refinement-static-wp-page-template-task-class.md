---
title: Static WP Page-Template Refinement — Missing Task Class
source: ClickUp task 869d7v6p0 (Phase 5 BCC Ecosystem Page) refinement, 2026-05-10
type: pattern
date_integrated: 2026-05-10
tags: [clickup-refinement, wordpress, task-budgeting, fe-tooling-allocation]
relevance_to_jengo: extends the task-class allocation table in clickup-refinement.md so Jengo doesn't over-trim FE-heavy WP page tasks and burn 4-6 unnecessary cycles
---

# Static WP Page-Template Refinement — Missing Task Class

## What happened

Refining 869d7v6p0 (`Phase 5 — BCC Ecosystem Page` for `a client-insights` WordPress theme) burned 6 trim passes (3932 → 3267 → 3103 → 3007 → 2831 → 2563 → 2487 → 2476 chars). All 6 cycles came from one root cause: I started writing prose without running Phase 2.6 budget allocation, then defaulted to a symmetric 3-section split when the task is plainly FE-dominant.

## Why the existing SDK/FE-tooling row didn't fire

The current detection signal in `clickup-refinement.md`:

> **SDK / widget / FE-tooling** — title has SDK/widget/embed/bundle/CDN/`.d.ts` AND Phase 2 says "no new endpoints, no schema" → 60/15/25

The Phase-2 half matched perfectly (Backend section was literally `None — no CPT, meta, REST, or migration`). The title half (`Phase 5 — BCC Ecosystem Page`) matched no keyword in {SDK, widget, embed, bundle, CDN, .d.ts}. So the row didn't fire and the implicit fallback became 33% per section, even though Backend would consume <5% of body.

## The pattern this captures

WordPress / static-site / theme-template tasks are a real recurring class in the a client Insights, a client project, Vloerenhuis, Bliek, and Prohydrosystems lists. They share:

- New `page-*.php` / `single-*.php` / `template-*.php` file
- HTML markup + CSS rules dominate (long FE section)
- Backend is a single line ("None — static template" or "register CPT in `functions.php`")
- Test infra rarely exists; smoke gate is a 2-3 line manual checklist

Symmetric 33% split costs 4-6 trim passes per task. FE-tooling 60/15/25 lands first or second pass.

## Proposed skill update

Extend the SDK/FE-tooling row's detection signal:

> title has **SDK/widget/embed/bundle/CDN/`.d.ts`/page/template/landing/static** AND Phase 2 says "no new endpoints, no schema, no React mount"

The added title keywords (`page`, `template`, `landing`, `static`) catch WP-theme tasks. The added Phase-2 clause (`no React mount`) keeps the row from over-firing on full-stack feature tasks that happen to mention "page" in the title.

## Cross-reference

- `clickup-refinement.md` Phase 2.6 — task-class allocation table
- `refinement-comment-preservation-as-default.md` — Phase 2.5 prediction (also skipped on this task)
- This task burned ~4 cycles before invoking comment-preserve in addition to the budget miss; combined cost was the 6 trim passes
