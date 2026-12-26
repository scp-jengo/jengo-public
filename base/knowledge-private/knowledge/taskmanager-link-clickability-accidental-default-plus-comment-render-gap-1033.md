---
title: TaskManager description links work by StarterKit accident; comments have zero link/markdown rendering anywhere
source: JengoWork task 1033 refinement (board 3), 2026-08-30
type: pattern
date_integrated: 2026-08-30
tags: [taskmanager, jengowork, tiptap, markdown, ui-parity, refinement]
relevance_to_jengo: extends the existing 3-way task-detail-surface-parity pattern with a new
  dimension (link/markdown rendering, not just missing buttons) and flags a fragile "works by
  accident" library-default dependency worth pinning explicitly next time this file is touched
---

# Task descriptions get clickable new-tab links only because nobody configured the Link extension

## Core Claim

`frontend/src/MarkdownEditor.tsx` (Tiptap v3, the only place task descriptions render — always
in editable WYSIWYG mode, no separate read-only view) uses bare `StarterKit` with no explicit
`Link` extension config. `@tiptap/user@example.com` happens to bundle
`@tiptap/user@example.com` with defaults `autolink:true`, `openOnClick:true`,
`HTMLAttributes:{target:"_blank", rel:"noopener noreferrer nofollow"}` — so both bare URLs and
markdown `[text](url)` syntax already render as new-tab-opening `<a>` tags, but purely as an
accidental side effect of an unconfigured library default nobody intentionally chose. There is
zero test coverage of this in `MarkdownEditor.test.tsx`. Any future `StarterKit.configure()`
change (e.g. disabling `link: false` to swap in a custom link UI) would silently break this with
no test to catch it.

Meanwhile comments have NO markdown/link rendering pipeline at all, in either surface that shows
them: `TaskEditor.tsx:430` and `BatchReview.tsx:224` both render `<div className="comment-text">
{c.comment_text}</div>` — plain React text interpolation. And `BatchReview.tsx:213` shows the
task description itself in a raw `<textarea>`, which structurally cannot render links under any
circumstance regardless of what's typed into it.

## Generalized pattern (4th instance of the surface-duplication family)

Prior docs (`jengowork-board1-mixes-jengoagi-meta-and-taskmanager-ui-tickets-task469.md`,
`taskmanager-batchreview-missing-copylink-1001-confirms-parity-gap-pattern.md`) already
established that `BoardView`/`Lane`, `TaskEditor.tsx`, and `BatchReview.tsx` are three
independently-hand-rolled task-detail surfaces with no shared component — a feature added to one
doesn't propagate to the others. This task confirms the same failure mode applies to *rendering
pipelines*, not just UI affordances (buttons): comments never got ANY markdown treatment in
either surface that displays them, and BatchReview's description field never got the Tiptap
treatment the main editor has (it's a legacy plain `<textarea>`).

## Implications for Jengo

- Before scoping a "link/formatting doesn't work in X" TaskManager ticket, check whether X's
  renderer is Tiptap-based (gets StarterKit defaults, likely already works) or plain text
  interpolation (`{value}` in a `<div>`/`<textarea>` — never renders markup at all). Comments and
  BatchReview's description field are confirmed in the latter category as of 2026-08-30.
- When implementing this fix, make the working-by-accident Link behavior explicit
  (`Link.configure({...})`) and add a test — don't just leave it as an implicit StarterKit
  default a future refactor could silently regress.
- Extends the "check all three surfaces" rule: also check whether each surface's *rendering
  mechanism* (not just presence of a feature) actually matches before assuming parity.

## Connections to Existing Knowledge

- `taskmanager-batchreview-missing-copylink-1001-confirms-parity-gap-pattern.md` — the
  button/affordance version of this same 3-surface duplication problem.
- `jengowork-board1-mixes-jengoagi-meta-and-taskmanager-ui-tickets-task469.md` — original 2-way
  version of the pattern.

## Outcome (refinement, this session)

Task 1033 refined with Problem/Solution/Done-when/How-to-test/How-to-review/Technical notes
naming all three gaps (pin the Link config explicitly, add comment rendering to both surfaces,
swap BatchReview's textarea for a read-only render of the main editor's pipeline). No open
the owner-level decision — moved straight to `refined`.
