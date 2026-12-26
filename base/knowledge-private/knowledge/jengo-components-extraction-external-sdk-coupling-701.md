---
title: jengo-components extraction cluster — ninth coupling mode, a UI primitive hard-wired to an external SaaS SDK (task 701, Button/Modal/ErrorBoundary)
date: 2026-08-26
category: clickup-refinement
status: active
---

# Task 701 — react/layout Button, Modal, ErrorBoundary

Refined backlog → refined on 2026-08-26. Part of the same 14+-task `jengo-components`
extraction cluster documented in
[[jengo-components-extraction-cluster-hard-predecessor-676]] (list 5, "SEO God" board,
tasks 699-704 — the `react/*` batch).

## The finding

The prior eight documented coupling modes in this cluster are all either a concrete
in-stack class dependency (DbContext, a sibling component's data-model type) or a
missing/wrong source path. Task 701 surfaces a **ninth, distinct mode**: a UI primitive
with a hard `import` of an external third-party SaaS SDK baked directly into its logic.
`seo-god/frontend/src/components/ErrorBoundary.tsx` calls `Sentry.captureException(...)`
directly inside `componentDidCatch` — copying it as-is into `jengo-components` would mean
every consuming project either needs Sentry configured (even if it doesn't want error
tracking) or ships a component that silently no-ops/errors without a Sentry provider.

Also confirmed a milder, adjacent smell in the same task: `Button.tsx`'s Tailwind classes
reference **custom theme tokens** (`primary-500`, `danger-500`, `success-500`,
`gray-950`) defined in SEO God's own `tailwind.config`, not built into Tailwind's default
palette. This isn't a hard coupling (no import, no runtime dependency) but it's a silent
failure mode: a consuming project without matching theme tokens gets an unstyled button
with zero error, exactly the kind of thing `verification-first` warns doesn't self-report.

## The fix pattern

Same shape as the DbContext/concrete-class fix used elsewhere in this cluster — replace
the hard dependency with an injection point — but the injection point here is a React
prop, not a constructor parameter: `onError?: (error: Error, errorInfo: ErrorInfo) =>
void`, defaulting to `console.error`. The component stays fully functional with zero
external deps; a consumer that wants Sentry (or any other tracker) wires it through the
prop instead of the library forcing one specific vendor.

For the Tailwind-token case, the fix isn't code — it's documentation. The README must
name the exact theme tokens the copied component's classes depend on, so a consuming
project knows to add them (or accepts the unstyled fallback consciously) rather than
discovering it via a silently-broken UI.

## Principle

When extracting a UI (not backend-service) component into a shared library, check its
imports for third-party SaaS SDKs (analytics, error tracking, payments client-side keys)
with the same suspicion applied to DbContext/concrete-class coupling on the .NET side —
and check its className/style values for theme tokens that may not exist outside the
source project's own design-system config. Neither shows up in a `tsc --noEmit` pass;
both are silent at build time and only visible by reading the file or by a runtime/visual
check.

## Connections

- [[jengo-components-extraction-cluster-hard-predecessor-676]] — parent doc, now
  documents nine coupling/gotcha modes across three JengoWork boards; this is the ninth.
- [[jengo-components-extraction-source-coupling-decoupling-pattern-703]] — the .NET-side
  sibling of this same "inject instead of hard-depend" fix shape.
