---
title: TipTap 3 Markdown round-trip — guard onChange, don't trust parse→serialize identity
source: JengoWork task 799 (taskmanager repo), 2026-08-28
type: pattern
date_integrated: 2026-08-28
tags: [tiptap, markdown, wysiwyg, react, round-trip, taskmanager]
relevance_to_jengo: taskmanager's own task-description editor now uses this pattern; any future Jengo project embedding a Markdown WYSIWYG editor (jengo-desktop, jengo-web, coachingplatform notes, etc.) will hit the identical trap.
---

# TipTap 3 Markdown round-trip — guard onChange, don't trust parse→serialize identity

## Core Claims

1. TipTap 3 ships an official `@tiptap/markdown` extension (co-versioned with `@tiptap/core`,
   e.g. both at `3.30.5`) that gives `editor.getMarkdown()` and
   `content`/`setContent(md, {contentType:'markdown'})` — a real Markdown-in/Markdown-out
   editor, no HTML or ProseMirror JSON ever needs to touch the stored value.
2. Parsing a Markdown string into the ProseMirror doc and immediately re-serializing it
   (`parse → serialize`) is **not guaranteed byte-identical** to the original string, even
   with zero user edits in between — CommonMark's paragraph→list adjacency (a `- ` list
   starting on the line immediately after a paragraph, no blank line) round-trips with an
   inserted blank line, because the serializer joins sibling block nodes with a fixed `\n\n`
   separator regardless of how "tight" the original source was.
3. Therefore: any component that calls `getMarkdown()` unconditionally on save — including on
   an editor session where the user never actually touched anything — will silently reformat
   descriptions that were never edited. For a task-tracker description field, that's a real
   correctness bug (an agent's carefully-formatted refinement-pipeline description gets
   mutated by opening and re-saving it with no changes).
4. TipTap 3 also changed a React-integration default from v2: `useEditor()` no longer forces a
   component re-render on every ProseMirror transaction unless `shouldRerenderOnTransaction:
   true` is explicitly passed. A toolbar's `editor.isActive('bold')`-style active-state
   highlighting will silently never update without this flag.

## Key Concepts

- **`@tiptap/markdown`'s `MarkdownManager`** registers `parseMarkdown`/`renderMarkdown` hooks
  per node/mark extension (Bold, Heading, BulletList, TaskList/TaskItem, Code, etc. — these
  come bundled as extension config fields once `@tiptap/markdown` 3.30+ is installed, no
  separate wiring needed per node type).
- **TaskList/TaskItem** (`@tiptap/extension-task-list` / `-task-item`) are literal re-exports
  of the same nodes from the newer unified `@tiptap/extension-list` package that StarterKit's
  own `BulletList`/`ListItem`/`ListKeymap` come from — safe to mix, no node-name collision.
  DOM shape: `<ul data-type="taskList"><li data-checked="true|false"><label><input
  type=checkbox>...</label><div>...</div></li></ul>` — note the `<li>` itself carries
  `data-checked`, NOT `data-type="taskItem"` (a natural-looking but wrong CSS/query selector
  to reach for). `TaskItem` ships a real `addNodeView()` with its own checkbox
  click→transaction wiring, so a native `<input type=checkbox>` `.click()` in a test genuinely
  exercises the same code path a real user click does.
- **Keyboard shortcuts are pre-registered, don't add your own**: Bold=`Mod-b`,
  Heading=`Mod-Alt-{level}`, BulletList=`Mod-Shift-8`, TaskList=`Mod-Shift-9`,
  Code=`Mod-e` — all live inside `@tiptap/extension-list`/`-bold`/`-heading`/`-code`'s own
  `addKeyboardShortcuts()`.

## Architecture / Mechanism

The fix is architectural, not a serialization tweak: **never call `getMarkdown()` except in
direct response to a genuine user edit.**

```tsx
const programmatic = useRef(false)
const editor = useEditor({
  extensions: [...], content: value, contentType: 'markdown',
  shouldRerenderOnTransaction: true,   // needed for toolbar isActive() highlighting
  onUpdate: ({ editor }) => {
    if (programmatic.current) return   // skip: this update was OUR OWN setContent call
    onChange(editor.getMarkdown())
  },
})

// Resync when `value` changes from OUTSIDE (switching records) — guarded so it
// doesn't look like a user edit, and skipped when already-equivalent so a
// mid-typing cursor never gets reset by our own state round-trip.
useEffect(() => {
  if (!editor) return
  if (editor.getMarkdown().trim() === value.trim()) return
  programmatic.current = true
  editor.commands.setContent(value, { contentType: 'markdown' })
  programmatic.current = false
}, [value, editor])
```

Empirically confirmed via a throwaway probe (`new Editor({...}).onUpdate` counter):
`onUpdate` does **not** fire during initial construction (even with `content`+`contentType:
'markdown'` set), but it DOES fire on every `editor.commands.setContent(...)` call, and again
on any real edit command. So the guard is necessary and sufficient — construction is already
safe, only the explicit resync call needs the ref.

With this guard: an unedited record's state is never touched by the editor at all, so
`save()` sends back the exact original string — trivially, not "closely", round-trip safe.
Only a genuine edit re-serializes, and reformatting a few blank lines elsewhere in the
document as a side effect of a real edit is normal, expected WYSIWYG-editor behavior (Notion,
GitHub, etc. all do this too) — it is NOT the bug the guard exists to prevent.

## Implications for Jengo

- **Test this exact property directly, not via raw parse→serialize identity.** Mount the real
  component with a real sample (ideally the task/record's own live content) and an `onChange`
  spy; assert the spy is never called after mount with no interaction. This is strictly more
  precise than testing `parse(md) → serialize()` equality, which — as this task discovered —
  can spuriously "fail" on adjacency-sensitive input the real component never actually
  reformats, because the component never calls `getMarkdown()` in that path at all.
- **Toolbar CSS/query selectors for TaskList**: use `ul[data-type="taskList"] li` scoping, not
  `li[data-type="taskItem"]` — the latter matches nothing.
- Any future Jengo project embedding a similar "raw Markdown, but edit it formatted" field
  (jengo-desktop notes, coachingplatform kennisbank, jengo-web docs) should reach for this
  exact pattern rather than re-deriving it — including in jsdom+vitest test setup (`Editor`
  from `@tiptap/core` constructs fine headless in jsdom; a native checkbox `.click()` via
  `@testing-library/react` genuinely exercises TaskItem's real node-view wiring, no mocking
  needed).

## Connections to Existing Knowledge

- Builds directly on task 465/PR #4 (taskmanager's prior read-only Markdown renderer,
  `Markdown.tsx`, now deleted/replaced) — see AGENT_PROGRESS.md task 465 entries in the
  `taskmanager` repo for that predecessor's own dependency-light regex-based approach, which
  this task's `MarkdownEditor.tsx` fully supersedes as the description field's shared editor.
- See `jengo-knowledge-private/knowledge/headless-orchestration-no-browser-mcp-transient-playwright-install.md`
  for the general "no browser MCP in headless orchestration → transient Python Playwright
  install" pattern also used to verify this task end-to-end.

## Review Verification (independent, separate session)

A subsequent REVIEW-flow session (same day, before merging PR #18) independently reproduced
every claim above against a live instance rather than trusting the implementer's own report —
per the standard "a PR's own claimed verification is a claim to falsify, not a fact to
inherit" review posture. Method: isolated `dotnet` instance (own port, own throwaway SQLite
db via `ConnectionStrings__Default` env override, `Auth:DevUser` dev-bypass cookie via
`GET /api/auth/login`), seeded tasks through the real API, drove the real built SPA
(`npm run build`'s own `wwwroot` output, no separate dev server needed) with Python
Playwright. Confirmed live: (1) a markdown-heavy description opened and saved with **zero**
interaction returns byte-identical via a fresh `GET /api/v2/task/{id}` — the round-trip guard
holds under real DOM/React timing, not just in the vitest/jsdom harness; (2) ticking a real
`<input type=checkbox>` and saving writes `- [x]` on exactly that line, with the rest of the
document renumbered/reformatted (expected, not a bug, since an edit did occur); (3) the
toolbar Bold button on an empty description produces `**bold via toolbar**` in the saved
Markdown; (4) a plain non-Markdown description round-trips unchanged. This closes the gap
between "the implementer's own Playwright run says X" and "an independent session reproduced
X" for this specific PR — useful precedent for how cheaply a full live round-trip check can be
built for any future TipTap-based editor review (isolated backend + throwaway db + dev-bypass
cookie + Playwright, no mocking, ~15 minutes end to end).

## Actionable Takeaways

- When wiring any TipTap-based (or similar block-editor-based) Markdown round-trip: guard
  `onChange`/`onUpdate` against programmatic content-setting calls with a ref, don't rely on
  the serializer being format-preserving.
- Pass `shouldRerenderOnTransaction: true` to `useEditor()` in TipTap 3 whenever toolbar
  active-state highlighting (or any other UI reading live editor state) is needed — it is no
  longer the default.
