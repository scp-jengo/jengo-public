---
name: jengomail-frontend-no-responsive-css-3544-refined
description: JengoMail frontend (frontend/src/App.css) has zero @media queries; exact list of fixed-width layouts that break on mobile, found while refining task 3544
metadata:
  type: project
---

Refining JengoMail task 3544 ("JengoMail needs to look perfect on mobile too") found the app has
**zero `@media` queries anywhere** in its one stylesheet (`frontend/src/App.css`, 653 lines) —
not a partial gap, a total one. `index.html`'s viewport meta tag is already correct, so this is
purely a CSS/layout problem, not a missing-setup one.

Concrete fixed-width offenders identified (line numbers approximate, grep the class names to
relocate):
- `.app` — the 3-pane Mail layout, `grid-template-columns: 280px 380px 1fr` (folder list /
  message list / reading pane, all three always visible)
- `.chat-layout` — 2-pane grid, `240px 1fr`
- `.proposals-layout` sidebar — fixed `480px` / `max-width: 45vw`
- `.topnav` — flex row, no `flex-wrap`, 8 nav buttons + brand + user text, nothing collapses
- `.modal` — fixed `width: 380px`, **no `max-width`** — literally wider than a 320-360px phone
  viewport

**Why it matters:** the next session that implements task 3544 (once it reaches `todo`) doesn't
need to re-grep the whole stylesheet to find the scope — this list + the task's own Done-when
already names every layout that needs a breakpoint. Collapsing Mail's 3 panes into a mobile
drill-down flow needs a small "which pane is active" state change in `MailView.tsx`, not CSS
alone — flagged in the task's Technical notes too.

**How to apply:** trust this list as the starting point for the implementation PR's diff, but
re-verify at implementation time (line numbers drift). Follow the CLAUDE.md pattern for
verifying a responsive fix — an overflow-only check (`scrollWidth <= clientWidth`) is necessary
but not sufficient; also take an actual screenshot at the target viewport, since a layout can
resolve with zero horizontal overflow while still squeezing text unreadable
(`jengo-knowledge-private/knowledge/responsive-css-text-squeeze-without-horizontal-scroll.md`).
