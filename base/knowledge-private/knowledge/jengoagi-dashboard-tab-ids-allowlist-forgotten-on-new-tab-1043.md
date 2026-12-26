---
title: JengoAGI dashboard — new tabs get added to the tab list but forgotten from TAB_IDS, breaking cold-load deep links
source: task 1043 (JengoWork board 1, Jengo AGI), review session, 2026-09-01
type: pattern
date_integrated: 2026-09-01
tags: [jengo-agi, dashboard, hash-router, vue, review-checklist]
relevance_to_jengo: recurs every time a new dashboard tab is added — same file every time, same gap every time
---

# JengoAGI dashboard — TAB_IDS cold-load allow-list forgotten on new tab additions

## Core Claim

`wwwroot/index.html`'s hand-rolled hash router (see
[[jengoagi-dashboard-hand-rolled-hash-router-non-anchor-menu-buttons-1002]] for the sibling
anchor-vs-button gap in the same router) has TWO independent places a tab must be registered,
and only one of them is obvious:

1. The `tabs` computed array (feeds the sidebar `<nav>` render) — adding a tab here is the
   visible, natural-feeling step.
2. `const TAB_IDS = [...]` (a plain hardcoded array near the top of `setup()`, used only by
   `tabIdFromHash()` to validate a fresh page-load's `location.hash`) — easy to forget entirely,
   since nothing about adding tab #1 visually prompts editing a second, unrelated-looking array.

`tabIdFromHash()` falls back to `'agents'` for any hash not in `TAB_IDS`, silently, with no
console warning. In-app tab clicks work perfectly regardless (they set `activeTab` directly via
`@click`, never going through `tabIdFromHash()`) — only a COLD load (a bookmark, a shared link, a
manual refresh while sitting on the tab) is affected, which is exactly what makes this easy to
miss in a normal in-app review pass or Playwright click-through: whoever tests always mid-session
navigates there and never actually cold-loads `#/<newtab>`.

## Evidence

- `git show develop:wwwroot/index.html | grep 'TAB_IDS ='` (before task 1043's PR #133):
  `['agents','pipeline','projects','config','inbox','ideas','builds','health','backups']` — no
  `'nodes'`, even though the Nodes tab has existed in `tabs`/`activeTab==='nodes'` render blocks
  for a while (task 651-era). This is the FIRST confirmed instance.
- PR #133 (task 1043, Developers tab) added `{id:'developers', ...}` to `tabs` and
  `if (t==='developers') loadDevelopers()` to the `watch(activeTab, ...)` hook — faithfully
  mirroring every existing convention EXCEPT the one nobody had gotten right before it either. It
  did not touch `TAB_IDS`. Confirmed by grepping the PR's own diff — zero hits for `TAB_IDS`.
- Reviewed and merged anyway (task 1043, this session): the gap is pre-existing (predates this
  PR, already present for `'nodes'`), low severity (in-app navigation unaffected, only a cold
  deep-link degrades to a wrong-but-harmless fallback tab), and explicitly NOT what the task's own
  "How to review" line asked for ("New tab follows the existing hash-router convention, not a
  plain `<a href>`" — it does follow the convention; the convention itself has always had this
  hole). Noted as a follow-up in the merge comment rather than blocking.

## Implications for Jengo

- **For any future jengo-agi dashboard task that adds a new tab:** grep `TAB_IDS =` in the same
  diff review pass as the `tabs`/`activeTab==='...'` additions — a new tab id present in one and
  absent from the other is the tell, and it's a one-line fix (append the new id to `TAB_IDS`).
- Whoever eventually fixes this for `'nodes'`/`'developers'` should fix BOTH in one pass rather
  than doing it tab-by-tab as each gets separately noticed — the two current holes are peers, not
  independent bugs.
- Structurally, this is the same class of "two places must agree, nothing enforces it" gap as a
  frontend/backend field-whitelist drift (see the SHARED-SNAPSHOT-REUSE-FOR-NEW-PURPOSE / DoD
  review-checklist entries in the orchestration prompt) — just localized to one file instead of
  spanning frontend/backend.

## Connections to Existing Knowledge

- [[jengoagi-dashboard-hand-rolled-hash-router-non-anchor-menu-buttons-1002]] — same router, same
  file, different gap (missing `<a href>` for ctrl/middle-click vs. missing cold-load allow-list
  entry). Read both together before touching this router.

## Actionable Takeaways

- Add a `TAB_IDS` grep to the standing review checklist for any jengo-agi PR that adds a
  dashboard tab (this doc IS that checklist entry — link it from future review sessions).
- Not urgent enough to file as its own ClickUp fix-it task on its own (harmless fallback, not a
  data or security issue) — bundle the real fix into whichever next PR touches this router anyway.
