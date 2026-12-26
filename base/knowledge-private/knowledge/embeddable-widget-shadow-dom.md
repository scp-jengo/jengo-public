---
title: Embeddable third-party widgets — Shadow DOM + Vite IIFE bundle pattern
source: Trip Planner widget task 869cp02h1 (2026-04-30)
type: pattern
date_integrated: 2026-04-30
tags: [widget, shadow-dom, vite, embedding, iife, css-isolation, react]
relevance_to_jengo: Reusable recipe for any future "drop-in widget on someone else's site" task — applies to chat widgets, support buttons, opt-in forms, A/B test overlays.
---

# Embeddable third-party widgets — Shadow DOM + Vite IIFE bundle

## Core claim

For an Intercom-style widget that loads on arbitrary host pages, **Shadow DOM
+ a single IIFE bundle is the canonical pattern**, not iframe and not a plain
`<div>` injection. Iframes lose host-page integration (URL/event-loop access
gone). Plain divs leak host CSS in and widget CSS out.

## The recipe

### 1. Bundle as a single self-contained IIFE

`vite.widget.config.ts`:

```ts
export default defineConfig({
  plugins: [react()],
  publicDir: false,        // don't copy public/ into the widget output
  define: { 'process.env.NODE_ENV': JSON.stringify('production') },
  build: {
    outDir: 'dist-widget',
    cssCodeSplit: false,
    minify: 'oxc',         // see Vite-8 gotcha below
    target: 'es2018',      // covers all evergreen browsers
    lib: {
      entry: resolve(__dirname, 'src/widget/index.tsx'),
      name: 'WidgetName',
      formats: ['iife'],
      fileName: () => 'widget.js',
    },
    rollupOptions: { output: { extend: true } },
  },
});
```

React-19 + a small chat panel = ~200 KB raw / 60 KB gzipped. Acceptable.

### 2. Mount inside a Shadow DOM

```ts
const host = document.createElement('div');
host.id = 'my-widget-host';
host.style.cssText = 'all: initial; position: static;';
document.body.appendChild(host);

const shadow = host.attachShadow({ mode: 'open' });

const styleEl = document.createElement('style');
styleEl.textContent = buildStyles(config);  // all CSS as a single string
shadow.appendChild(styleEl);

const mountPoint = document.createElement('div');
shadow.appendChild(mountPoint);

createRoot(mountPoint).render(<App />);
```

The `:host { all: initial }` rule resets any inherited styles at the boundary.

### 3. Three configuration paths

a. **`data-*` attributes on the script tag** — `document.currentScript.dataset` reads them.
b. **`window.YourWidgetConfig`** set BEFORE the script loads — for SPAs that build config dynamically.
c. **JS API** — `window.YourWidget.{open, close, toggle, sendMessage, destroy}` for programmatic control after load.

Merge order: `DEFAULTS << data-* << window config`. Window config wins because it can be set after the script tag is templated by SSR.

### 4. Imperative controller pattern (React state ↔ external API)

The widget needs a `window.YourWidget.open()` API that mutates React state.
Direct `setState` exposure is brittle. Use a controller object:

```ts
// controller.ts
function createController(initialOpen: boolean) {
  const state = {
    open: initialOpen,
    reactSetter: null as null | ((open: boolean) => void),
  };
  return {
    setOpen: (open: boolean) => {
      state.open = open;
      state.reactSetter?.(open);
    },
    isOpen: () => state.open,
    registerReactSetter: (fn) => { state.reactSetter = fn; },
  };
}
```

The React component registers its setter via `useEffect` on mount; the
external API calls `controller.setOpen()` which updates both the cached
boolean (so `isOpen()` is correct sync) and the React state.

## Vite 8 gotcha — `minify: 'esbuild'` is broken without explicit dep

Vite 8 deprecated `transformWithEsbuild` but the default `minify: 'esbuild'`
still tries to call it. Build fails with:

```
Error: Failed to load `transformWithEsbuild`. It is deprecated and it now
requires esbuild to be installed separately.
Caused by: Cannot find package 'esbuild'
```

**Fix:** set `minify: 'oxc'` in the Vite config (oxc is bundled). Or install
esbuild as a separate dep.

This bites every Vite-8 lib-mode build until oxc becomes the default. Worth
remembering for any future bundle config in this repo.

## ESLint react-refresh trap

`eslint-plugin-react-refresh` complains when an entry `.tsx` file has a
side-effect `init()` call AND exports a React component. Splitting the
component into its own file removes the warning. This is purely a HMR-friendliness
rule; the build works fine either way. Just structure: `index.tsx` =
side-effect entry, `Component.tsx` = pure component, `helpers.ts` =
non-component utilities.

## Z-index for hostile hosts

Set the launcher z-index to `2,147,483,000` (just below `INT_MAX`). Many host
pages use 1,000,000+ for their own modal stacks; standard 999 or 9999 gets
buried. This is the ceiling-strategy — anything below INT_MAX is a hill the
host can climb over.

## Demo / verification matrix

When testing CSS isolation, build five host pages with deliberately
conflicting stacks:

1. **Bootstrap 5** — verify reset-heavy framework doesn't reach in
2. **Tailwind preflight** — verify utility-first preflight doesn't reach in
3. **Hostile legacy CSS** — global `* { ... !important }`, confirms `:host { all: initial }` holds
4. **Dark theme blog** — confirms widget's light theme survives a dark host
5. **SPA with high-z modal + JS config** — confirms z-index ceiling + JS API path

## Implications for Jengo

- This pattern is the answer for any future "embed our chat / support / form
  on the customer's site" task. No need to re-derive.
- Iframes are now reserved for the case where you genuinely need a separate
  origin (cross-origin auth, untrusted host). Otherwise Shadow DOM wins.
- The Vite-8 oxc fix should be applied to any new widget config in this
  codebase until Vite stabilizes.

## Connections to existing knowledge

- `space-agent-ai` (browser-side self-modifying agent) — same DOM-injection
  surface; could share the Shadow DOM mount harness if the space-agent ever
  needs deeper isolation.
- `passwordmanager-deploy` — different deploy pattern (full SPA), but same
  IIFE bundling lessons would apply if a vault embed widget is ever needed.

## Actionable takeaways

1. New embeddable-widget task → start from this recipe, skip the design phase.
2. Vite 8 lib build failing with esbuild error → set `minify: 'oxc'`.
3. ESLint react-refresh error in an entry file → split the component out.
4. When in doubt about z-index → use `2147483000` and document the choice.
