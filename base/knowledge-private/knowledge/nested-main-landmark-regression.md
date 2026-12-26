---
title: Nested <main> regression during partial a11y refactor
source: Refinement of ClickUp task 869cyqcpk (Brand2Boost MainLayout.tsx)
type: pattern
date_integrated: 2026-04-18
tags: [accessibility, wcag, react, refactoring, axe-core, landmarks]
relevance_to_jengo: Common failure mode when an a11y audit is implemented incrementally — earlier pass adds one landmark, later pass adds another, result is two nested landmarks that violates WCAG more than the original non-landmarked markup did.
---

# Nested `<main>` regression during partial a11y refactor

## Core Claims

1. Partial accessibility refactors can regress WCAG compliance. Adding a `<main>` wrapper while another `<main>` exists upstream creates nested landmarks.
2. axe-core's `landmark-one-main` rule fires on zero AND on >1. Both failure modes look like "landmark present" to a casual reader; only the tool distinguishes them.
3. `<main>` is a document-level landmark. Nesting it makes screen readers ambiguous about where "the page" starts — the very problem skip-to-main was supposed to solve.

## Key Concepts

- **Landmark**: a semantic HTML element (`<main>`, `<nav>`, `<aside>`, `<header>`, `<footer>`, `<section aria-label>`) that assistive tech uses as a navigation anchor.
- **landmark-one-main**: axe rule requiring exactly one `<main>` (or `role=main`) per document.
- **Skip link**: `<a href="#main">` as first focusable element; relies on a single unambiguous `#main` target.

## Architecture / Mechanism

Real case in `C:/Projects/client-manager/ClientManagerFrontend/src/components/layouts/MainLayout.tsx`:
- L403: outer `<main className="flex-1 min-w-0 relative">` — added as a flex child.
- L425: inner `<main id="main-content" role="main">` — added later for full-page content.

Both render simultaneously on routes with `fullPageContent`. The outer was never demoted to `<div>`. Result: two `<main>` elements in DOM, `landmark-one-main` fails, skip-to-main's target (`#main-content`) doesn't match the spec (`#main`), and the mobile branch (L295) has neither id nor consistent label.

The same class of bug applies to `<nav>` (two navs, neither with `aria-label`) and multiple `<aside>` elements without distinguishing labels.

## Implications for Jengo

When refining a11y follow-up tasks:
- Never trust "landmark already present" without reading the whole layout tree. Count `<main>` / `<nav>` occurrences with grep before accepting the existing state as compliant.
- If two exist in the same layout, the refined task must explicitly instruct which one to demote to `<div>`, not just "add a skip link".
- Skip link `href` must match the chosen id. Codify the canonical id (`#main`) in the task spec.
- Mobile branches often diverge from desktop. Both must carry the same id.

## Connections to Existing Knowledge

- Memory `feedback_audit_tasks_are_findings_plus_backlog.md`: parent task 869cef879 was a WCAG audit; this is one of its follow-up tasks. Confirms the pattern: audit → findings → narrow fix PR + per-class backlog tasks.

## Actionable Takeaways

1. Before drafting any "add landmark X" task, grep the target file for existing occurrences of X.
2. Any a11y refinement task touching a layout must explicitly name the landmarks to keep, demote, or rename.
3. Integration test template for React + Vitest: `vitest-axe` (not jest-axe) is the right runner.

## Knowledge Graph Additions

- node: `nested-main-landmark-regression` (pattern)
- edge: `nested-main-landmark-regression` → `audit-tasks-are-findings-plus-backlog` (instance-of)
- edge: `nested-main-landmark-regression` → `wcag-audit-task-869cef879` (sub-pattern-of)
