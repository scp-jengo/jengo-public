---
title: SEO God has two unrelated "multilingual" concerns — don't conflate them during refinement
source: task 869edurvn refinement, 2026-08-04
type: pattern
date_integrated: 2026-08-04
tags: [seo-god, refinement, i18n, ticket-scoping, clickup-refinement]
relevance_to_jengo: prevents a future refiner from misreading a "multilingual"/"language"-titled SEO God ticket as belonging to the wrong existing feature cluster
---

# SEO God: "multilingual" means two completely different things depending on who's speaking

## Core Claims

1. SEO God's ClickUp list (901215927087) already has a large, mostly-`testing`-status cluster of ~10 tickets (869e66e0v, 869e60t4k, 869e60mj2, 869dpf0xf, 869dpf0wx, 869dpf0wr, 869dpf0wh, 869dpf0w5, 869cvz9fu, 869day06f, plus done task 869cy8ahn) about detecting and syncing multilingual **customer WordPress websites** — WPML/Polylang/STM detection, per-language SEO metadata, locale-aware Schema.org output. This is entirely backend + WordPress-plugin-facing: SEO God analyzing sites that are themselves multilingual.
2. Separately, task 869edurvn ("the whole interface must be multilingual") asked for SEO God's **own SaaS dashboard** — the React frontend a human logs into to use the tool — to support multiple UI languages. This is a completely different concern: it's about SEO God's own product chrome (nav, buttons, settings), not about any customer website.
3. As of 2026-08-04, the SEO God frontend (`frontend/`, Vite + React 19 + TS) has **zero** i18n infrastructure for its own UI — no react-i18next/react-intl, no translation JSON files, no LanguageContext, no language switcher anywhere. All ~70 page components and ~105 shared components render hardcoded English JSX. This is a genuinely greenfield ask, unrelated to and not blocked by the existing WPML/Polylang cluster.
4. The backend `ApplicationUser` entity (Hazina.Auth.Core, table `AspNetUsers`) has no `PreferredLanguage`/`Locale` column — there's nowhere server-side to persist a chosen UI language yet.
5. Playwright e2e specs (`frontend/tests/e2e/*.spec.ts`) assert literal English UI text in several places (`full-integration.spec.ts`, `knowledge-sources-edit-url.spec.ts`, etc.) — any i18n rollout that changes the default language, or that doesn't keep English as the untouched default, will break these tests.

## Key Concepts

- **Content-multilingual** (existing, well-built): SEO God helps analyze/optimize *customer* websites that serve multiple languages via a WP plugin (WPML/Polylang/STM). Detection, translation-field sync, locale-aware SEO scoring.
- **App-multilingual** (new, unbuilt as of this writing): SEO God's *own* dashboard UI translated for its own users. Zero shared code/infra with the above.

## Key Relations

- A ticket titled with "multilingual"/"language"/"translat*" in the SEO God list is NOT reliably about the WPML/Polylang cluster — check whether the ticket's subject is "the websites we analyze" vs "the tool itself" before assuming it belongs to the existing feature family.
- The existing cluster being in `testing` status does not make an app-UI-multilingual ticket a duplicate or a follow-up of it; they share zero code paths (one is `.NET` backend + WP plugin sync, the other is greenfield frontend i18n).

## Implications for Jengo

When refining (or reviewing) a SEO God ticket that mentions "multilingual"/"language," explicitly classify it as content-multilingual vs app-multilingual before searching for a predecessor/duplicate — searching the wrong cluster wastes a dedup pass and can wrongly link an unrelated PR as a "predecessor."

## Connections to Existing Knowledge

- General pattern of "two independent mechanisms in the same repo answering a similarly-named concern" — see clickup-refinement.md pitfall #115 (REST endpoint vs `$wpdb`-direct legacy page) for the same shape of error in a different repo.

## Actionable Takeaways

- When a "whole interface must be X" style ticket names a huge existing surface (70+ pages, 105+ components) with zero existing infra, scope the refined ticket to a **foundation pass** (infra + shell/nav + one settings surface) rather than "every page," and name the remaining surface explicitly as follow-up scope in Technical notes — this is what was done for 869edurvn.
