---
title: Task's peer-dependency note overrides source's own implementation style — extraction task 697
source: JengoWork task 697 (board 2, a client Insights), jengo-components extraction cluster
type: pattern
date_integrated: 2026-09-06
tags: [jengo-components, extraction-cluster, react, i18n, peer-dependencies, design-decision]
relevance_to_jengo: guides how to read "Technical notes: Peer-dependencies: X + Y" on any future extraction task where the peer-dep library differs from what the source file actually uses
---

# Peer-dependency note signals a redesign, not a literal port

## Core Claim

When a jengo-components extraction task's "Technical notes" names a specific peer-dependency
library, and the SOURCE file being extracted does not use that library (it hand-rolled the
same capability itself), the correct read is: **rebuild the extracted component as a thin
layer on top of the named library, not a literal copy-and-adapt of the source's own
implementation.** The peer-dependency note is a forward-looking design instruction, not a
description of what the source already does.

## Evidence

Task 697 ("i18n-infrastructuur extraheren naar react/i18n") named `react-i18next` + `i18next`
as peer dependencies in its technical notes. The actual source
(`a client-platform/backend/frontend/src/i18n/LanguageContext.jsx`) uses NEITHER — it hand-rolls
its own dot-notation key resolver (`resolve(obj, key, params)` walking a plain JS object with
`{{param}}` interpolation), imports 6 bundled translation files directly, and fetches the
canonical language list from a client's own `/api/translations/languages` REST endpoint.

A literal "copy and adapt" following the usual cluster convention (à la
`react/forms/confirm-dialog`, which DOES port the source's actual logic almost 1:1, only
stripping styling/icon deps) would have produced a component that still doesn't use
react-i18next/i18next at all — directly contradicting the peer-dependency note. The correct
implementation instead:

- Delegates ALL translation lookup to `react-i18next`'s `useTranslation()`/`t()` — the
  extracted package's own resolver logic is deleted entirely, not adapted.
- `LanguageProvider` becomes a thin "which language is active" state layer: tracks the
  current language, persists it to localStorage under a configurable key, and calls
  `i18n.changeLanguage()` so any existing `useTranslation()` call site elsewhere in the
  consumer's app re-renders automatically (this is how react-i18next's own subscription
  model works — no bespoke pub/sub needed).
- The 6 bundled translation files and the API-driven language-fetch are both left behind
  entirely (not merely "generalized") — they're exactly the kind of "translation content"
  the task's Done-when list explicitly asks to keep consumer-supplied.

## Why This Generalizes

This is the same "read the technical notes as instructions, not observations" lesson as
[[jengo-components-extraction-fabricated-components-md-catalog-detail-708]] and
[[jengo-components-extraction-task-body-fabricated-capability-no-catalog-row-709]], but the
polarity is inverted: those two are about a catalog row or task body *overclaiming* what the
source does (fabricated capability → correct by ignoring the false claim). This one is about
a technical note UNDERCLAIMING what the extraction should look like relative to the source
(true design instruction → correct by NOT anchoring on the source's own approach). Before
starting any extraction task with an explicit "Peer-dependencies: X" line, check whether the
source file actually imports X. If it doesn't, treat X as the target architecture and budget
time for a genuine redesign, not a port — including deleting source logic that duplicates
what X already provides (don't keep a redundant custom resolver "just in case").

## Actionable Takeaway

On any future jengo-components extraction task: read the "Peer-dependencies" line in
Technical notes FIRST, before opening the source file. If the source doesn't import that
library, the task is asking for a rebuild-on-top-of-library, not a copy-adapt — plan file
structure and API surface around the library's idioms (e.g. `useTranslation()`, `i18n`
instance, `I18nextProvider`) rather than the source's own internal architecture.

## Connections to Existing Knowledge

- [[jengo-components-extraction-fabricated-components-md-catalog-detail-708]] — same
  "verify claims against the real source" discipline, inverted polarity
- [[jengo-components-extraction-source-coupling-decoupling-pattern-703]] — general pattern
  for what to strip when decoupling a source component from its project
- [[jengo-components-extraction-cluster-hard-predecessor-676]] — cluster index/predecessor
  tracking
