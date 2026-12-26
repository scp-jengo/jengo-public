---
title: jengo-components extraction — task Done-when phrased as "preserve X" can require adding X, not just copying the source
source: JengoWork task 694 (jengo-components: Extract ConfirmDialog to react/forms)
type: pattern
date_integrated: 2026-09-05
tags: [jengo-components, react, extraction, accessibility, done-when, source-audit]
relevance_to_jengo: applies to every future react/*-extraction task in this cluster whose Done-when list names specific behaviors ("accessibility maintained", "keeps existing validation", etc.) rather than leaving them implicit
---

# jengo-components extraction — task Done-when phrased as "preserve X" can require adding X

## Core Claim

Task 694's Done-when list read "Toegankelijkheid behouden: focus-trap, ESC sluit, ARIA-rol
dialog, focus keert terug bij sluiten" ("Accessibility **maintained**: focus-trap, Escape
closes, ARIA dialog role, focus returns on close") — phrasing that reads as "keep the
source's existing behavior intact." The actual source
(`a client-platform/backend/frontend/src/components/ui/ConfirmDialog.jsx`) only had two of
the four: ARIA role + Escape-to-close. It had **no real Tab focus-trap** (autofocus on open,
but `Tab` could walk focus out of the dialog into the page behind it) and **no
focus-restore-on-close** (the element that opened the dialog never got focus back).

Treating "behouden" (maintained/preserved) as proof the behavior already existed and
therefore only needed porting verbatim would have shipped an extraction that silently
dropped 2 of 4 named acceptance criteria — with no build/test signal, since the source had
no tests covering focus behavior at all.

## Key Concepts

- **A Done-when item naming a SPECIFIC behavior is a testable acceptance criterion, not a
  description of the source's current state.** Whether the source actually already has that
  behavior is an empirical question to check by reading the source code and testing it, not
  something to infer from the task's verb choice ("preserve"/"maintained"/"kept intact").
  This generalizes beyond accessibility: the same trap applies to "keeps existing
  validation", "same error handling as source", "identical retry behavior" — any Done-when
  phrased as continuity language should still be checked against the literal source, and any
  gap between the two should be closed, not carried forward as "that's what the source did."
- **Silent gaps don't show up in a green build/test run of the SOURCE project** — a client-
  platform's own test suite (if any exists for this component) would not fail on a missing
  focus-trap, because nothing in that codebase exercises Tab-key navigation through this
  dialog. The extraction's OWN new test suite is the only thing that can catch this, which
  means the tests must be written against the Done-when list's literal wording, not against
  "does it behave like the source did" — those two targets diverge exactly when this trap
  fires.

## Architecture / Mechanism

Concretely, for `react/forms/confirm-dialog/ConfirmDialog.tsx`:
- Focus-trap: a `keydown` listener on `document` (capture phase) intercepts `Tab`, computes
  the panel's focusable elements via a `querySelectorAll` allow-list, and wraps focus at
  both ends (`Shift+Tab` from the first element goes to the last, `Tab` from the last goes
  to the first) — the source had zero code for this.
- Focus-restore: `document.activeElement` is captured in a ref when the dialog's `open`
  effect runs, and refocused in that effect's cleanup — the source's `useEffect` had no
  cleanup logic touching focus at all.

Both were straightforward ports of a well-known focus-trap idiom, not hard to write — the
risk here isn't difficulty, it's skipping the check because the task's own wording implied
there was nothing to add.

## Implications for Jengo

Before starting ANY react/*-extraction task in this repo whose Done-when list names a
specific behavior with continuity language ("maintained", "preserved", "kept", "same as"),
read the actual source implementation for that exact behavior first and note explicitly
whether it's present, partial, or absent — don't assume the verb choice answers the
question. Write the extraction's tests against the Done-when list's literal wording
regardless of what the audit finds; a gap becomes a new addition (documented in the
component's own README "What changed from source" section, matching the convention already
established by `react/auth/permission-gate/README.md`), not a scope violation.

## Connections to Existing Knowledge

- [[jengo-components-react-auth-convention-plus-hierarchy-generalization-711]] — the
  README "What changed from source" convention this task also follows.
- [[jengo-components-extraction-cluster-overview]] — parent cluster index.

## Actionable Takeaways

- Audit the literal source behavior against every named Done-when item before writing any
  extraction code, regardless of whether the task's wording suggests the behavior already
  exists.
- Document every gap found (and closed) explicitly in the component's README, the same way
  a deliberate generalization is documented — this is a genuine improvement over the
  source, worth stating plainly rather than passing off as a faithful port.
