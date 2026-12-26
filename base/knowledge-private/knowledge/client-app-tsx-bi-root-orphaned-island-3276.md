---
name: a client-app-tsx-bi-root-orphaned-island-3276
description: a client-platform's App.tsx/TypeGrid/CategorySlider React island (mounted at #bi-root) is entirely dead -- no PHP template emits the mount point
---

# a client-platform: App.tsx's `#bi-root` island is fully orphaned (task 3276, 2026-09-11)

`wordpress/react-frontend/src/App.tsx` (the component rendering `CategorySlider`,
`TypeGrid`, and the `.bi-marquee` brand-stamp block) only ever mounts through
`main.tsx`'s `islands` array, keyed to `document.getElementById('bi-root')`
(`{ id: 'bi-root', render: () => (window.biData ? <App /> : null) }`).

Repo-wide `git grep -n "bi-root\|biData\s*=" origin/develop -- '*.php'` returns **zero
hits** — no WordPress template anywhere in the repo emits `#bi-root` or sets
`window.biData`. The entire `App.tsx` subtree (`CategorySlider`, `TypeGrid`,
`.bi-marquee`) is unreachable dead code, same failure shape as the already-documented
`TypePage.tsx` island removal noted inline in `main.tsx`'s own comment ("TypePage is
no longer an island... this was dead code").

`/types/` (`archive-bcc_type.php`) still groups by era for its own purposes
(`$by_era` array, used for the `.bi-types-pills`/`.bi-types-pill` JS filter UI), so
era grouping itself is NOT regressed — it's just implemented as a separate,
non-React, server-rendered mechanism now. `TypeGrid.tsx`'s own `.bi-era-header*` CSS
(main.css) was confirmed dead as a direct consequence and removed in task 3276.

**Reusable check for any future ticket touching this island:** before assuming
`CategorySlider`/`TypeGrid`/`App.tsx`/`.bi-marquee` render anywhere live, re-run the
same repo-wide grep for `#bi-root` / `window.biData` in `*.php` — if it's still
empty, treat the whole subtree as dead, not just the piece a given ticket names.
Removing the `.tsx` files themselves (not just their CSS) is a legitimate, larger
follow-up cleanup — out of scope for task 3276, which only removed the CSS.

See also the sibling dead-code pattern: `a client-react-frontend-public-css-dead-copy-3006-refined.md`.
