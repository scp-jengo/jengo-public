---
title: A CSS attribute selector beats a same-order class selector — only a real screenshot caught it, not the functional test
source: JengoWork task 404 (jengo-live-meeting, "Host meetings in our own system")
type: pattern
date_integrated: 2026-08-15
tags: [css, specificity, verification, playwright, headless-orchestration]
relevance_to_jengo: extends the existing "UI work needs a real browser check" VERIFICATION GATE rule with a concrete case where a passing functional Playwright test and clean syntax checks both missed a real, user-visible rendering bug.
---

# A CSS attribute selector beats a same-order class selector — only a real screenshot caught it

## Core Claims

1. `input[type="text"]` (element + attribute selector, specificity `(0,1,1)`) beats a plain
   class selector like `.name-input` (specificity `(0,1,0)`) regardless of source order —
   attribute selectors weigh the same as class selectors, so adding one more selector
   segment always wins the tie.
2. A functional Playwright test (fill the field, submit, assert the value) does not catch
   this — the field works correctly, it just renders wrong (uppercase, letter-spaced,
   because it silently inherited an unrelated sibling input's styling meant for a 6-char
   meeting code).
3. `node --check`, ESLint-equivalent static checks, and a passing E2E flow all report clean.
   Only an actual rendered screenshot surfaced the bug.

## Key Concepts

- **CSS specificity tie-break by selector kind, not by "class vs ID" alone.** The common
  mental shortcut ("classes beat elements, IDs beat classes") is right in isolation but
  wrong once a rule COMBINES an element type with an attribute selector — `input[type="text"]`
  is not "just an element selector," it's element+attribute, tying a plain class in weight
  and winning any earlier-declared, single-class rule through source order, and losing
  outright to an ID-qualified rule.
- **The fix that's actually robust:** don't fight specificity with more classes — use
  `input[type="text"]#name-input` or, simplest, just `#name-input` (ID specificity `(1,0,0)`
  beats everything short of `!important` or another ID rule).

## Architecture / Mechanism

This repo (`jengo-live-meeting`) already had a generic rule for the 6-character meeting-code
field:
```css
input[type="text"] {
  font-size: 1.4rem;
  letter-spacing: 0.25em;
  text-transform: uppercase;
  font-weight: 700;
}
```
Adding a new "Je naam" (display name) `<input type="text">` with a scoped `.name-input`
class silently inherited all of that — the new field rendered in bold uppercase letter-spaced
text meant for a short code, not a person's name. `node --check`/inline-script syntax
validation and a full Playwright functional test (`page.fill('#name-input', 'the owner')` then
proceeding through the flow) both passed clean, because the FIELD WORKED — it just looked
wrong. Caught only by taking an actual screenshot of the rendered home page and eyeballing it.

## Implications for Jengo

- This is a second, distinct failure mode under the existing "UI work needs a real browser
  check" rule (see the CLAUDE.md "Browser MCP / Playwright" bullet list) — the first class of
  failure that list already documents is *functional* (wrong DOM order, wrong data), this one
  is *purely visual* (correct DOM/function, wrong render) and neither `tsc`/build cleanliness
  nor a passing E2E assertion will ever catch it on its own.
- When adding ANY new form field/element to a page that already has broad element-level CSS
  rules (`input[type="text"]`, `button`, `textarea`, etc.), grep the stylesheet for that
  element selector BEFORE writing a new scoped class for it — don't assume a new class
  automatically wins.
- If a same-page-real-browser screenshot is cheap (transient Playwright is already the
  established pattern on this host — see
  `jengo-knowledge-private/knowledge/headless-orchestration-no-browser-mcp-transient-playwright-install.md`),
  take one for every new/changed visible field, not just the primary feature under test —
  it's a few extra lines and it is the only check in the whole verification stack that would
  have caught this.

## Connections to Existing Knowledge

- Extends the "Browser MCP / Playwright" bullet list in `jengo-system-private/CLAUDE.md`
  (headless-orchestration verification patterns) with a visual-only failure mode.
- Same session also implemented a new-peer-initiates WebRTC signaling pattern (offer/answer/
  ICE relayed over an existing app WebSocket, no SFU) for adding live audio to a previously
  transcription-only meeting app — standard WebRTC practice, not a novel finding on its own,
  but the concrete implementation (`jengo-live-meeting` PR #3) is a reusable reference if
  another Jengo project needs peer-to-peer audio signaled over its own existing WS/HTTP
  channel instead of standing up a dedicated signaling server.

## Actionable Takeaways

- Grep the stylesheet for existing element-level selectors (`tag[attr=...]`, bare `tag`)
  before adding a new class-scoped rule to an element of the same tag — specificity ties
  favor the attribute/element selector, not source order.
- Prefer ID-scoped overrides (`#field-id`) over class-scoped ones when the goal is
  "override a broader existing rule for exactly this one field" — it's specificity-safe by
  construction and doesn't require auditing every existing selector's weight.
- Always take at least one real screenshot of a new/changed visible element, even when a
  functional E2E test already covers it — the two checks catch different failure classes.
