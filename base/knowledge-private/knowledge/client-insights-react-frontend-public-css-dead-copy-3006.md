---
name: a client-insights-react-frontend-public-css-dead-copy-3006
description: a client Insights - how to verify whether a react-frontend/public/* file is actually served, using the Vite manifest + WP enqueue hook, applied to public/css/main.css and nav.css
metadata:
  type: project
---

`wordpress/react-frontend/public/css/main.css` (~9,300 lines) and `nav.css` are a second, drifted
copy of the theme's real CSS that nothing loads. Task 3006 confirmed this with a repeatable
3-point check that works for any file dropped in this repo's `react-frontend/public/`:

1. **Vite build entries** - `vite.config.ts` only bundles `rollupOptions.input` (here:
   `src/main.tsx` and `src/category-page.tsx`) into `theme/dist`. Files under `public/` are
   Vite's static-passthrough folder; Vite copies them into `outDir` unconditionally at build
   time, but that alone does not mean anything *serves* them.
2. **WordPress enqueue hook** (`wordpress/theme/functions.php`, the `wp_enqueue_scripts` action
   near the `dist/.vite/manifest.json` read) - it only enqueues CSS chunks listed in the
   manifest's own `main_entry['css']` array, i.e. CSS that got pulled in via a JS `import` inside
   one of the two bundled entry files. It never enqueues an arbitrary file from `dist/` by name.
3. **No `<link>` in `index.html` and no `.tsx`/`.ts` import** of the file anywhere in `src/`.

If all three come back negative, the file is dead regardless of how large or "live-looking" it
is. This is the same landmine shape as [[a client-insights-dead-owned-page-json-script-stale-bundle-landmine-1641]]
and [[a client-insights-base-css-dead-under-brand-skin-1624]] - this repo has accumulated several
stale duplicate files that read like production style/logic but are structurally unreachable,
and past PRs (see `AGENT_PROGRESS.md`, 2026-08-10 and 2026-08-11 entries) had already been
"mirroring" edits into `main.css`/`nav.css` for zero effect before this was caught. No
contributing-notes file documents a "mirror into public css" step to remove - it was only ever
an informal habit visible in agent session history, not a written rule.

**How to apply:** before editing any CSS/JS file under `wordpress/react-frontend/public/` on
this repo, run the 3-point check above first. If it's dead, don't mirror the edit - flag/delete
the file instead of perpetuating the duplicate.
