---
title: react-dropzone's `disabled` option never sets the native input `disabled` attribute; react-image-crop needs a module-level test mock, not real interaction
source: JengoWork task 695 (jengo-components, ImageDropzone + PhotoCropModal extraction)
type: discovery
date_integrated: 2026-09-06
tags: [react-dropzone, react-image-crop, testing, vitest, jsdom, jengo-components]
relevance_to_jengo: jengo-components' react/media and future react/data extractions will keep reusing react-dropzone and, per this task's own technical notes, react-image-crop; both traps are silent (no error, no crash) and reproduce identically for any future consumer/test writer in this repo.
---

# react-dropzone `disabled` + react-image-crop test-mocking gotchas

## Core Claims

1. `useDropzone({ disabled: true })` does **not** set the native `disabled` HTML attribute
   on the `<input type="file">` it returns via `getInputProps()`. It instead nulls out the
   `onClick`/`onDrop`/`onKeyDown` handlers it would otherwise attach. A test asserting
   `input.disabled === true` fails even though the disabled behavior is fully correct.
2. `react-image-crop`'s `ReactCrop` component drives its drag/resize interaction off real
   pointer events plus `getBoundingClientRect()`/`ResizeObserver` geometry — none of which
   jsdom meaningfully implements (no real layout engine, no `ResizeObserver` at all).
   Attempting to simulate an actual crop-drag gesture in a jsdom test is not practical.

## Key Concepts

- **`getInputProps()`'s handler nulling pattern:** react-dropzone's internal
  `composeHandler` returns `null` for `onClick`/`onChange` etc. when `disabled` is true,
  rather than the library adding a `disabled` DOM attribute. This is intentional — it
  still lets a project apply its own `disabled`-looking style via the returned root/input
  props' class list (react-dropzone tracks `isFocused: isFocused && !disabled` for exactly
  this) without fighting native `disabled` semantics.
- **Module-boundary mocking for untestable-in-jsdom interactive widgets:** the standard
  fix for a rich third-party widget whose real interaction can't be simulated in jsdom
  (react-select, react-datepicker, react-image-crop, etc.) is `vi.mock('react-image-crop',
  () => ({ default: FakeComponent, ...FakeUtilFns }))` — replace the whole module with a
  minimal fake that renders `children` (so the real `<img>` still mounts) plus a
  test-only affordance (a button) to fire the real callback props (`onChange`/`onComplete`)
  with synthetic values. This tests the CONSUMING component's own wiring (what it does
  with a completed crop), not the library's internal drag math — which is out of scope
  for our tests; it's an independently tested upstream library.

## Implications for Jengo

- Any future `react-dropzone`-based extraction/test in jengo-components (or any project)
  should verify disabled behavior by confirming handlers don't fire (e.g. `fireEvent.change`
  + assert `onDrop` was never called) or by checking the CSS modifier class, never by
  reading `input.disabled`.
- Any future `react-image-crop`-based extraction (jengo-components' `react/media` catalog
  already lists client-manager's `MediaLibrary` + `PlatformCropModal` as an unextracted
  candidate) should reuse this same module-mock pattern rather than attempting a real
  jsdom drag simulation, and should also polyfill/avoid triggering `ResizeObserver` if a
  future test needs the REAL `ReactCrop` (e.g. for a snapshot/structural test) — jsdom has
  no native implementation at all.

## Connections to Existing Knowledge

- Same underlying principle as `[[headless-verify-vite-dev-server-spurious-context-error-use-preview-instead]]`-style entries: know the actual boundary of what a given headless environment can and cannot simulate, and route the verification to the layer that CAN prove it (module mock + component-wiring assertions here, vs. a real browser check for other visual/interaction tasks).

## Actionable Takeaways

- Don't assert `input.disabled` for a react-dropzone dropzone; assert on handler
  no-ops or class names.
- When extracting/testing a component wrapping a rich interactive third-party widget,
  default to a `vi.mock` fake at the module boundary rather than trying to drive real
  pointer/resize interactions through jsdom.
