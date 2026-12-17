---
title: react-dropzone's `disabled` option never sets the native input `disabled` attribute; react-image-crop needs a module-level test mock
type: pattern
---

# react-dropzone's `disabled` option never sets the native input `disabled` attribute; react-image-crop needs a module-level test mock

Two silent test traps when extracting or testing upload and crop components.

1. `useDropzone({ disabled: true })` does not set the native `disabled` attribute on the file input. It nulls the `onClick`/`onDrop`/`onKeyDown` handlers instead. A test asserting `input.disabled === true` fails although the behaviour is correct. Assert that handlers do not fire (for example `fireEvent.change` and check `onDrop` was never called) or assert a CSS modifier class.
2. `react-image-crop` drives drag and resize from real pointer events plus `getBoundingClientRect()`/`ResizeObserver`, which jsdom does not implement. Do not try to simulate a crop gesture. Mock the module at its boundary (`vi.mock('react-image-crop', ...)`) with a fake that renders `children` and exposes a test button which fires `onChange`/`onComplete` with synthetic values. This tests your component's wiring, not the upstream library's drag maths.

General rule: know what a headless environment can and cannot simulate, and route verification to the layer that can prove it (module mock for wiring, a real browser for visual interaction).
