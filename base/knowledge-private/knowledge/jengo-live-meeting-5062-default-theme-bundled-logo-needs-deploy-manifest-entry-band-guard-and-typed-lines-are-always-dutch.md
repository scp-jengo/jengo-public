---
title: jengo-live-meeting 5062 - a bundled logo in a default theme needs a deploy-manifest entry, a band guard, and a real-meeting render must send language-labelled lines
source: JengoWork board 6 task 5062 (follow-up of 5049), TODO session 2026-10-12, PR <github-org>/jengo-live-meeting#113
type: pattern
date_integrated: 2026-10-12
tags: [jengo-live-meeting, summary-pdf, theme, deploy-manifest, logo, jpeg, real-meeting-render, language, 5062, 5049]
relevance_to_jengo: any change that adds a non-JS file the server reads at runtime to jengo-live-meeting; any task that must show a PDF "from a real ended meeting" in both languages
---

# What happened

the owner accepted the style proposal ("take your recommended layout and style"), which was look B (navy `#0F172A`, green `#16A34A`,
the Jengo Meet icon as the logo). Making it the built-in default of `lib/summary-pdf.js` was a one-line theme edit; three things around it
were not obvious.

# 1. The deploy manifest cannot see a JPEG

`deploy_update.py` uploads an explicit `FILES` list, and `test/deploy-manifest.test.js` only walks `lib/*.js|sql`, `alexa/*.js`,
`public/js`, `public/css` and `public/*.html|svg`. A new `lib/assets/jengo-meet-logo.jpg` would have passed every test and shipped a PDF
without its logo (the loader falls back to "no logo" on purpose, so nothing would even have crashed). Fix: list the file in `FILES` and add
`.jpg` to the manifest test's `lib` walk, so forgetting it now fails a test. The manifest test's own mutation check (delete the entry,
watch it fail) is the proof. Same trap for any future non-JS asset under `lib/`.

# 2. A logo flattened onto the band is only valid on that band

A JPEG has no alpha, so the rounded icon is flattened onto the header colour (`#0F172A`, 384 px, from `public/favicon.svg`; PyMuPDF renders
the SVG, Pillow flattens). On any other band it shows as a navy square. Because `SUMMARY_PDF_THEME` files make every key optional, a theme
that only changed `primary` would have inherited the navy-square logo. Guard (`withoutMismatchedLogo`): the bundled logo is kept only when the
band colour is the default one; a theme that names its own `logo` always gets that one; a named logo that cannot be read means none (the
existing test `loadTheme ... bad-logo` pins that). The PDF writer rounds colours to two decimals, so the rendered band is (15,22,40) and the
logo corner (15,23,42): one or two levels apart, invisible.

# 3. Real-meeting render: typed lines are always Dutch

The summary PDF's language is the vote of the per-line `language` labels written to the transcript front matter. Lines sent as
`{type:'typed'}` carry no label, so the PDF is Dutch whatever was typed (that is why `summary-delivery-on-end.test.js` expects "Samenvatting
van ..."). To get an English PDF from a real ended meeting, send `{type:'transcript', isFinal:true, text, language:'en'}` over the WebSocket
(the server accepts the echoed label when it has no record of its own). A scratch driver that spawns the worktree's `server.js` with a
fake OpenAI and a fake bridge, holds the meeting over the WebSocket, ends it as the host and saves the PDF the bridge downloads from the
signed address produced both attachments; PyMuPDF `get_pixmap(dpi=90)` per page and a look at every page is the check. The model has to be
scripted when the host has no OpenAI key - say so in the task comment.

# Smaller things

- `npm ci` failed on better-sqlite3 (node-gyp) in the fresh worktree; `npm ci --ignore-scripts` is the documented fix
  (`better-sqlite3-13-npm-ci-ignore-scripts-prebuilds-host-has-no-visual-studio.md`). A directory junction to another worktree's
  `node_modules` also works for a one-off server run; remove it with `cmd /c rmdir` (not a recursive delete) before the worktree is removed.
- `gh` could not read check runs or workflow runs with the <ci-account> vault token (`Resource not accessible by personal access token`), so CI
  status of the PR was not visible; `mergeable_state: unstable` is all that shows.
- A TODO dispatch that is still at `todo` needs `busy` first: see `jengowork-todo-session-must-move-to-busy-first-review-needs-comment-after-busy-4789.md`
  (eighth recurrence this session).

Related: [[jengo-live-meeting-5062-summary-pdf-style-proposal-three-looks-rendered-by-real-generator-from-palettes-already-in-jengo-products]],
[[jengo-live-meeting-5049-summary-pdf-whatsapp-delivery-registry-plus-bridge-gate-signed-url-house-style-template-unreachable]].
