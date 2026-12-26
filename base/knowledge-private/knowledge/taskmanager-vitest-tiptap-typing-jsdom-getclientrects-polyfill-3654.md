---
title: TaskManager/JengoWork — simulating real typed/pasted input into a TipTap editor in Vitest needs a jsdom getClientRects/getBoundingClientRect polyfill
source: JengoWork task 3654 ("Replace the single-line comment input with the WYSIWYG markdown editor")
type: pattern
date_integrated: 2026-09-19
tags: [taskmanager, jengowork, vitest, jsdom, tiptap, prosemirror, testing]
relevance_to_jengo: MarkdownEditor.tsx (TipTap-based) is now used in at least three places in this repo (description field, comment composer, read-only comment display) and will likely be reused for more rich-text fields — any future session that needs to test real typed/pasted content into one of them will hit this exact crash.
---

# TaskManager: real typing/pasting into TipTap inside Vitest+jsdom crashes without a polyfill

## Core Claims

1. Every prior TipTap-editor test in this repo (`MarkdownEditor.test.tsx`) only ever drove the
   editor via a checkbox click (a NodeView-level DOM click ProseMirror handles specially) or by
   changing the `value` prop externally (`editor.commands.setContent`) — nothing had simulated
   an actual keystroke or paste event landing inside the `contenteditable` div and going through
   ProseMirror's real DOM-mutation/paste handling.
2. Doing so for real (mutate the DOM inside `.md-editor-content` + `fireEvent.input`, or
   `fireEvent.paste` with a `clipboardData` object) DOES reach ProseMirror's real transaction
   dispatch — `readDOMChange`/`doPaste` fire, the document updates correctly — but then crashes
   with `TypeError: target.getClientRects is not a function` (and, once that's stubbed,
   `target.getBoundingClientRect is not a function`) inside `EditorView.scrollToSelection` →
   `coordsAtPos` → `singleRect`. jsdom does no layout at all, so `Range`/`Element` never got
   these methods; any real ProseMirror-dispatched transaction (typing, pasting) tries to scroll
   the new selection into view and hits this gap. A checkbox click or an external `setContent`
   call never triggers this scroll path, which is why no earlier test noticed.
3. Fix: a small polyfill in the shared `frontend/src/test-setup.ts` (loaded for every test via
   `vite.config.ts`'s `setupFiles`) —
   ```ts
   if (!Range.prototype.getClientRects) { Range.prototype.getClientRects = () => [] as any }
   if (!Range.prototype.getBoundingClientRect) { Range.prototype.getBoundingClientRect = () => ZERO_RECT }
   if (!Element.prototype.getClientRects) { Element.prototype.getClientRects = () => [] as any }
   ```
   (`ZERO_RECT` a plain object with the `DOMRect` fields + `toJSON()`). `singleRect()`'s own
   fallback logic already handles an empty rect list gracefully (falls through to
   `getBoundingClientRect()`), so a real, non-crashing zero-size rect is a safe stand-in for
   "jsdom doesn't do layout."
4. Once patched, both mutate+`fireEvent.input` and `fireEvent.paste` reliably drive real
   TipTap document changes and fire `onChange` with the resulting markdown — confirmed via a
   `TaskDetailPanel.test.tsx` test that types a heading (via the toolbar's H2 button) + a
   bullet list line into the comment composer and asserts `api.addComment` is called with the
   exact resulting markdown string.

## Architecture / Mechanism

- Prefer the "mutate DOM inside the editor's first `<p>` + `fireEvent.input(el)`" technique
  over `fireEvent.paste` when the test just needs SOME real text in the doc — it's simpler and
  doesn't need a fake `clipboardData.getData`/`types` shape.
- A benign `"The current testing environment is not configured to support act(...)"` stderr
  warning appears on these tests (likely a ProseMirror-internal microtask outside the test's
  own `act()` block) — it does not fail the test and can be ignored.

## Implications for Jengo

Any future TaskManager/JengoWork test that needs to simulate a user actually typing or pasting
into ANY TipTap/MarkdownEditor-based field (not just the comment composer) can reuse this
polyfill for free — it's already in `test-setup.ts`, loaded automatically. No repo test had
exercised this path before task 3654, so this was previously an undocumented gap that would
have cost the same discovery cycle (assume typing "just works" in jsdom → get a confusing
uncaught-exception-after-test-passes vitest report → trace it back to `scrollToSelection`)
again on the next session that tried it.

## Connections to Existing Knowledge

- `taskmanager-local-dev-bypass-auth-playwright-verification.md` — the REAL-browser
  (Playwright/Chromium) verification recipe for this same repo; that path never hits this bug
  at all, since a real browser has real layout. This doc is specifically about the Vitest/jsdom
  unit-test path, a different, complementary verification layer.
- `taskmanager-tiptap-link-explicit-config-readonly-editable-1033.md` — prior TipTap-in-this-
  repo finding (link extension config, `editable:false` reuse for read-only rendering); this
  doc extends the "what's non-obvious about TipTap in this repo's tests" family.

## Actionable Takeaways

1. Before writing ANY Vitest test that types/pastes real content into a TipTap editor in this
   (or a sibling) repo, check whether `test-setup.ts` already has this polyfill — if the repo
   was forked/copied without carrying it, add it there first, not per-test-file.
2. If a Vitest run reports an "Unhandled Errors" section citing `prosemirror-view`'s
   `singleRect`/`coordsAtPos`/`scrollToSelection` AFTER a test that otherwise looks like it
   passed, this is almost certainly the missing-polyfill gap, not a real bug in the component
   under test — don't waste time trying to fix the component before checking this.
