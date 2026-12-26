---
title: TaskManager task 2972 round 3 — a synthetic paste-event test can pass while a real, nothing-focused Ctrl+V does nothing
source: JengoWork task 2972 (TaskManager board), PR #107 (merged, incomplete fix) vs. PR #112 (real fix)
type: discovery
date_integrated: 2026-09-16
tags: [verification-gap, react, focus, event-bubbling, playwright, paste, testing-failed]
relevance_to_jengo: a THIRD confirmed round on the same task after two prior "verified with a real Playwright run" claims both missed the same real-world failure mode — worth checking for on any feature whose bug report is literally "I did X and nothing happened" when the fix's own test only exercises an already-focused/already-set-up DOM state
---

# TaskManager task 2972 round 3 — synthetic paste dispatch masked a real focus-bubbling bug

## Core Claims

1. PR #93 shipped `onImagePaste` unwired (never passed by any caller) — see the round-2
   knowledge doc `taskmanager-paste-image-prop-added-never-wired-2972.md`.
2. PR #107 fixed the wiring AND added a panel-level fallback (`handlePanelPaste`, a React
   `onPaste` prop on `.task-detail-panel`) for pasting when the description editor doesn't
   have focus. Its own verification (per that PR's AGENT_PROGRESS entry and this task's
   ClickUp comments) used "real DOM paste events" via Playwright — but those were still
   `dispatchEvent(new ClipboardEvent('paste', ...))` calls fired directly on an element,
   the same technique the committed unit tests use (`fireEvent.paste(panel, {...})`).
3. the owner's testing-failed report was blunt: "Im pressing control v when i copied an
   image but nothing happened." Reproducing this LITERALLY (write a real image to the
   browser clipboard via `navigator.clipboard.write()`, open a task by clicking its card —
   do NOT click into any field — then `page.keyboard.press('Control+v')`) showed
   `document.activeElement` was `BODY` and the paste produced zero network activity and
   zero DOM change.
4. Root cause: `TaskDetailPanel` never focuses anything on mount (no `autoFocus` anywhere
   in the component or its parents `TaskEditor`/`BatchReview`). A paste event's target when
   nothing has focus is `document.body` (or `document.activeElement`, which defaults to
   `body`) — and `body` is an ANCESTOR of `.task-detail-panel`, not a descendant. DOM events
   only bubble from target up through ancestors; they never propagate down into unrelated
   descendants. A React `onPaste` prop on a div only ever fires for events whose target is
   that div or something nested inside it — so a paste with nothing focused can never reach
   it, no matter how correct the handler's internal logic is.
5. Both the unit tests and PR #107's own live-browser check fired the synthetic paste event
   *directly on* `.task-detail-panel` (or a focused child) — which trivially satisfies "is
   a descendant of the target" by construction, since the dispatch target defines where the
   event starts. This structurally cannot catch a "nothing is focused" bug, because the
   test never puts the DOM in that state.

## Key Concepts

- **Synthetic-dispatch tests validate handler logic, not event delivery.** Calling
  `element.dispatchEvent(new ClipboardEvent(...))` or testing-library's `fireEvent.X(el,
  ...)` proves "if this handler receives this event, it does the right thing" — it does
  NOT prove the event actually reaches that handler under real usage, because the dispatch
  itself picks the target. A bug in *whether* the event arrives (focus state, event
  delegation, an intervening `stopPropagation()`) is invisible to this style of test by
  construction.
- **A "live Playwright run" is not automatically a faithful reproduction of a bug report.**
  The PR #107 session's Playwright pass was real (real browser, real server, real API) but
  still dispatched the paste programmatically on a chosen target — matching the unit test's
  weakness, not the user's actual interaction sequence. "Real browser" and "real user
  interaction sequence" are separate axes; this task's two prior rounds only strengthened
  the first without strengthening the second.
- **When a bug report describes an action with no explicit setup step ("I pasted", not "I
  clicked into the field and pasted"), the setup step some other doc/test assumes is
  usually the actual bug.** the owner's report never mentions clicking into the description
  first — because from a user's perspective, "the task is open, I paste" is one action, not
  two. A test/fix that requires an implicit setup step the report doesn't mention is worth
  treating as a hint the code shouldn't require that step either.

## Architecture / Mechanism

Reproduction (Python Playwright, the faithful version):
```python
context = browser.new_context(permissions=["clipboard-read", "clipboard-write"], extra_http_headers={"Authorization": token})
page.goto(base_url)
page.evaluate("""async (b64) => {
    const bytes = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
    await navigator.clipboard.write([new ClipboardItem({'image/png': new Blob([bytes], {type:'image/png'})})]);
}""", png_b64)
page.click("text=<task title>")          # opens the task — nothing else clicked
page.keyboard.press("Control+v")         # real trusted keypress, real OS-level paste path
```
`document.activeElement` right after the click-to-open is `BODY` — confirmed via
`page.evaluate("() => document.activeElement.tagName")`.

Fix: replace the bubbled `onPaste` prop on the panel div with a `document`-level native
listener attached in a `useEffect` for the component's lifetime (reading the current
upload callback through a ref, declared above any early return per Rules of Hooks). A
`document`-level listener receives the paste event regardless of what (if anything) has
focus, since `document` is an ancestor of literally everything. The description editor's
own paste handler still claims a focused-in-editor paste first via `stopPropagation()`,
which genuinely halts the native event's bubbling before it reaches `document` (React's
synthetic `stopPropagation()` calls the real `Event.stopPropagation()`), so the two
handlers don't double-fire.

## Implications for Jengo

- For any "paste"/"drop anywhere" feature (not just images — same applies to drag-drop,
  global keyboard shortcuts, or any interaction meant to work "from wherever the user
  currently is"), verify with a reproduction that does NOT set up focus/selection state
  matching what the handler expects. Open the relevant view the way a user actually would
  (click a card, a nav link, a button) and stop there before performing the action under
  test — don't add an extra "click into the field first" step that isn't in the bug report.
- A bubbled `onPaste`/`onDrop`/`onKeyDown` React prop on a container div is fundamentally
  scoped to "something inside this div has focus" — it is not a substitute for "this
  feature should work regardless of focus," which needs a `document`/`window`-level native
  listener instead.
- Three rounds on the same ticket (PR #93 → #107 → #112) is a strong signal to re-examine
  the VERIFICATION METHOD, not just re-audit the code, once a second testing-failed report
  lands with essentially the same "nothing happened" phrasing — the first round's gap was a
  code wiring bug, the second round's gap was a test-fidelity bug, and only reproducing the
  human's literal steps (not a convenient proxy for them) surfaced the second one.

## Connections to Existing Knowledge

- `taskmanager-paste-image-prop-added-never-wired-2972.md` — round 2's finding (the wiring
  gap), which this doc's round 3 follows and is easy to conflate with at a glance since the
  user-visible symptom ("nothing happened") is identical for both root causes.
- `taskmanager-local-dev-bypass-auth-playwright-verification.md` (task 2972 addendum,
  2026-09-15) — the local-verification recipe this round reused unchanged; the recipe
  itself was never the problem, only the specific test steps built on top of it.

## Actionable Takeaways

- When a testing-failed report is phrased as a bare, no-setup action ("I pasted", "I
  clicked X", "I typed Y") and the prior fix's own verification silently assumed an extra
  setup step to make its own dispatch/selector work, suspect that the extra step IS the gap
  — reproduce the bare action first, before touching any code.
- For paste specifically: check `document.activeElement` immediately after whatever
  navigation gets you to the feature under test, before doing anything else. If it's `BODY`
  (or anything outside the feature's own DOM subtree) and the feature is meant to work
  "from anywhere," that's the reproduction, not a distraction.
