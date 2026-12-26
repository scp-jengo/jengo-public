---
title: Verifying a CSS ::after fade/gradient renders — content alone is not enough
source: task 869et6qpf (a client Insights, biography clamp fade fix)
type: discovery
date_integrated: 2026-08-31
tags: [playwright, css, pseudo-element, verification, headless-testing]
relevance_to_jengo: adds one more entry to the established a client-platform "headless verify"
  technique list in jengo-system-private/CLAUDE.md — this one is generic to any CSS-only
  ::before/::after visibility bug, not project-specific.
---

# Verifying a CSS `::after` fade/gradient renders — content alone is not enough

## Core Claim

`getComputedStyle(el, '::after').content` alone is NOT sufficient to tell whether a
`::after` pseudo-element is actually rendering. A CSS rule of `content: ''` (empty string,
the common idiom for a purely decorative pseudo-element like a fade gradient) computes to
the JSON-stringified value `"\"\""` (two literal double-quote characters) when read via
`getComputedStyle`/Playwright's `evaluate`, not `""`/empty/`null`. A naive check like
`content not in ('none', '""', 'normal', None)` treats that as "not rendered" — the exact
opposite of the truth — producing a false negative on the very case the test exists to
confirm (content:'' is precisely how a live, correctly-rendering fade element reads).

## Key Concepts

- `content: none` (the pseudo-element's default / how it reads when a selector doesn't
  match at all) → `getComputedStyle(..., '::after').content` is the literal string `"none"`.
- `content: ''` (a real, present, decorative pseudo-element) → reads as `'""'` (a
  JSON-quoted empty string), which is easy to mis-bucket as "empty ⇒ absent."
- The reliable secondary signal is a LAYOUT property the CSS rule also sets — here,
  `height: 3.5rem` on the gradient. `getComputedStyle(..., '::after').height` is `'56px'`
  when the rule applies, `'auto'` when it doesn't (pseudo-element has no box at all).

## Correct Check

```js
el => {
  const style = getComputedStyle(el, '::after');
  return style.content !== 'none' && style.height !== 'auto' && style.height !== '0px';
}
```

Content rules out "the selector doesn't match" (content stays at its `none` default);
height rules out "the selector matches but the element has no rendered box" (defensive,
covers the case where a future edit hides the fade via `display:none`/`height:0` instead
of failing the selector).

## Implications for Jengo

Any headless verification of a CSS-only visibility bug (fade gradients, `::before`
counters/badges, decorative overlays) should check BOTH the pseudo-element's `content` AND
a layout property the same rule sets, never `content` alone — and should not assume a
JSON-stringified empty string means "nothing there." This generalizes past this task: any
`content: ''`-style decorative pseudo-element hits the exact same trap.

## Connections to Existing Knowledge

Adds to the long-running `headless orchestration — no browser MCP` technique list in
`jengo-system-private/CLAUDE.md` (a client-platform section) — same family as the other
`getComputedStyle`-based verification patterns already logged there (e.g. the RTL
specificity-leak diff task, 869entfqw). See also the root-cause writeup for this specific
task: [[a client-fade-clamp-not-gated-on-real-overflow-869et6qpf]].

## Actionable Takeaways

When writing a Playwright assertion for "does this fade/decorative pseudo-element
actually render," always pair a `content !== 'none'` check with a real layout-property
check (height/width/background-size), and treat a JSON-stringified `'""'` as a POSITIVE
signal (the CSS rule matched and applied), not a negative one.
