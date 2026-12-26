---
title: TaskManager MarkdownEditor - show resolved/computed text via a widget decoration while hiding the raw source text, keeping the doc byte-identical
task: 1523 (round 2, testing-failed fix)
date: 2026-09-06
repo: taskmanager (<github-org>/taskmanager)
tags: [taskmanager, tiptap, prosemirror, decorations, contenteditable, click-handling]
---

## Context

Task 1523 shipped `#<number>` task-mention links (PR #67/#71) using a ProseMirror *inline*
decoration that just re-tags the raw `#1420` text as an `<a>` — the visible link text stayed
the literal number. the owner's testing-failed feedback (comment 5301) asked for two things:
(1) the link should show the referenced task's **title**, not the number, and (2) Ctrl+click
didn't reliably work.

## Insight 1: rendering computed text without touching the doc

`Decoration.inline` can only re-tag/re-attribute an EXISTING text range — it cannot replace
what text is shown. To show a resolved title while keeping the stored Markdown byte-identical
(`#1420` in, `#1420` out — this editor's round-trip guarantee, see
[[taskmanager-task-reference-linking-reuses-existing-route-resolution-1523]]), combine two
decorations over the same `[from, to)` range once the async resolution completes:

1. `Decoration.inline(from, to, { class: 'task-ref-hidden' })` + `.task-ref-hidden { display:
   none }` in CSS — hides the raw characters visually; they stay in the DOM and in the doc.
2. `Decoration.widget(from, () => <real DOM element>, { side: 0 })` — renders an actual
   `<a>` element with the resolved title as `textContent`, positioned at the same spot.

This is the standard trick for "mention"-style rendering when you deliberately do NOT want a
real ProseMirror node (which would need a custom Markdown serializer and would change the doc
schema) — pure decorations, zero risk to the stored value or `onChange` firing.

## Insight 2: a click handler that always `preventDefault()`s breaks Ctrl+click

The original click handler did this for every click on the decorated anchor, unconditionally:
```js
event.preventDefault()
window.open(href, '_blank', 'noopener,noreferrer')
```
This also intercepts Ctrl/Cmd/Shift+click and middle-click — hijacking the browser's own
native "open link in new background tab" gesture and replacing it with a JS `window.open`
that can't replicate "background tab" semantics and is more likely to be treated as a popup
by some browsers/extensions on a modified click.

**Fix**: only handle the plain, unmodified left click (`button === 0`, no ctrl/meta/shift) —
that's the ONE case contenteditable actually needs help with (its default behavior there is
just to place the caret, not navigate). For everything else, `return false` and let the
browser's native anchor behavior take over — modern browsers (confirmed live in Chromium,
task 1523) already support Ctrl/Cmd-click and middle-click on a real `<a href
target="_blank">` even inside a `contenteditable` region, specifically so users can follow
links while editing.

```js
if (event.ctrlKey || event.metaKey || event.shiftKey || event.button !== 0) return false
event.preventDefault()
window.open(href, '_blank', 'noopener,noreferrer')
return true
```

## Insight 3: live-verifying this class of fix doesn't need admin bootstrap

TaskManager's `POST /api/boards` only forbids **customers** (`IsCustomer`), not non-admin
humans — the dev-bypass cookie login (`Auth:DevUser` in `appsettings.Development.json`) has
no IAM role claims and is therefore NOT admin (`IamAuthorization.IsAdmin` requires an
`admin` role claim or an API-key/agent principal), but it can still create a board, its
default lanes, and tasks in the `backlog` lane freely. A from-scratch Playwright
verification of a board/task feature does not need any special seeding or a real IAM admin
role — just log in via `/api/auth/login` (dev bypass) and call `POST /api/boards` +
`POST /api/items` directly.

## Reuse

Any future TaskManager rendering feature that needs to show something OTHER than the raw
stored text (e.g. a future `@mention` showing a resolved user's name, or a link preview
showing a page title) should reach for the widget-decoration + hidden-raw-text pattern above
rather than inventing a new Node type. Any future click-interception in a `contenteditable`
region should gate on `event.button === 0 && !ctrlKey && !metaKey && !shiftKey` before
`preventDefault()`, to avoid re-breaking Ctrl/Cmd/middle-click.
