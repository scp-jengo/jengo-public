---
title: vite-plugin-pwa's default manifest.webmanifest has no IIS MIME mapping
source: task 1168, Password Manager (owner/passwordmanager), PR #61
type: discovery
date_integrated: 2026-09-01
tags: [vite, vite-plugin-pwa, iis, pwa, mime-type, deploy]
relevance_to_jengo: "Several Jengo-managed projects (Password Manager, and any other Vite frontend deployed to IIS via web.config, per the pattern already documented in the Downloads-page task) share this exact deploy shape. Any future PWA/manifest work on an IIS-hosted Vite app hits the same silent gap."
---

# vite-plugin-pwa's default manifest.webmanifest has no IIS MIME mapping

## Core Claims

1. `vite-plugin-pwa` (workbox `generateSW` mode) defaults to writing the web app manifest as `manifest.webmanifest`, not `manifest.json`.
2. IIS has no built-in MIME mapping for the `.webmanifest` extension. Unless a site's `web.config` adds one explicitly, IIS serves the file with a 404/"MIME type not configured" error rather than the JSON content.
3. This gap is invisible in local dev (`vite dev`/`vite preview` serve it fine) and only surfaces in production on IIS — exactly the kind of gap the VERIFICATION GATE's "clean local build" evidence cannot catch.

## Key Concepts

- **`manifestFilename`** — a `vite-plugin-pwa` `VitePWA()` option that overrides the default `manifest.webmanifest` output filename.
- Password Manager's `frontend/public/web.config` already carries a `<staticContent><mimeMap>` block mapping `.json` → `application/json` (added for other JSON assets), but nothing for `.webmanifest`.

## Architecture / Mechanism

Two ways to close the gap:
1. Add `<mimeMap fileExtension=".webmanifest" mimeType="application/manifest+json" />` to `web.config`.
2. Set `manifestFilename: 'manifest.json'` in the `VitePWA()` plugin config, riding the existing `.json` mapping that's already there for other reasons.

Option 2 was chosen for task 1168: zero IIS config risk (no new `web.config` change to a shared static-content block that also carries security headers), and it matches the task's own literal wording ("a valid manifest.json").

## Implications for Jengo

Before shipping any `vite-plugin-pwa` (or any new static asset with a non-standard extension) integration on a project deployed via `frontend/public/web.config` + IIS, check the target extension against the existing `<mimeMap>` list. A clean `npm run build` and even a real Playwright check against `vite preview` will NOT catch this — `vite preview`'s dev HTTP server has its own MIME handling, unrelated to IIS's. The only way to catch it pre-deploy is to read `web.config` and manually verify the emitted filename's extension is covered.

## Connections to Existing Knowledge

- `passwordmanager-extension-downloads-page-1142-pr60-review.md` (memory) — same project, established that `wwwroot` static files (and by extension anything under `frontend/public/`) are served pre-auth via IIS; same deploy pipeline (`scripts/server/build-agent.py`) applies here.
- General pattern: any new static build output extension on an IIS-hosted Vite/React app in this ecosystem should be checked against `web.config`'s `staticContent` block before assuming "build succeeded" means "will be served correctly in production."

## Actionable Takeaways

- When configuring `vite-plugin-pwa` (or similar manifest/plugin-generated static assets) for any IIS-deployed project in this ecosystem, either rename the output to an extension IIS already maps, or add the extension explicitly to `web.config`.
- Add "check `web.config`'s MIME map against every new static asset extension the build now emits" to the mental checklist for IIS-deployed frontend tasks — it's cheap (one grep) and the failure mode is silent (no build error, no local-preview error, only breaks in production).
