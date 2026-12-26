---
title: JCW i18n pilot tasks (3522/3523/3524) were refined against a premise that ad-hoc portal i18n had already overtaken
source: task 3523 TODO dispatch, 2026-09-21 (jengo-cloud-workspace develop @ 0f9475d)
type: discovery
date_integrated: 2026-09-21
tags: [jengo-cloud-workspace, i18n, blocked-predecessor, stale-premise, task-3522, task-3523, task-3524]
relevance_to_jengo: a "hard predecessor still blocked" check is not only a stop signal - it is also the moment to re-verify the task's own Problem statement against current develop
---

# What happened

Task 3523 ("i18n pilot 2": language switcher + preference persistence + error-page keys)
was dispatched as TODO. Its Done-when item 1 is "3522 (pilot 1: jengo-i18n.js adapter +
en/nl.json catalogs) merged". 3522 is `blocked`, waiting on 3516/3517/3519 (the
jengo-i18n check/translate CLI and adapters in jengo-components), all also `blocked` and
unimplemented. Correct handling: post one comment, set `blocked`, build nothing.

# The non-obvious part

The Problem text says "The JCW portal has no way to choose English or Dutch". That was
already false on develop:

- `e656264` (2026-09-18, "Add EN/NL multilingual support to workspace portal"): a
  `STRINGS` dict (en/nl), `t()`, `getLang()` (localStorage `jcw_lang` -> `navigator.language`),
  `setLang()`, an EN/NL button, all inline in `portal/index.html`.
- `406070b` (2026-09-18): `--lang` passthrough in pool-adduser / provisioner (workspace
  CLAUDE.md language directive) - a different layer, unrelated to the UI switcher.

What genuinely does NOT exist (the real remaining scope of 3523):
- server-side persistence in `onboarding.json` via `readOnboard`/`writeOnboard` (server.js:181)
- `language` in the `/api/config` response (server.js:827)
- `noWorkspace()` in router.js:322 still renders hardcoded English (and the admin link
  hardcodes Dutch "Open workspace-beheer")
- API error keys for UI-facing endpoints

The same overlap probably hits 3522: its "extract ~66 strings" work is largely already
done as the inline `STRINGS` dict - the job is closer to "migrate STRINGS into en/nl.json".

# Why refinement missed it

The refinement session verified the cited server.js/router.js items and the proposal
section, but did not `git log -S "i18n"` / grep index.html for an existing switcher. The
the owner-authored commit landed outside any ClickUp/JengoWork task, so no task, PR title or
comment referenced it.

# How to apply

- On any i18n/l10n/"add X switcher" task in JCW: grep `portal/index.html` for `STRINGS`,
  `getLang`, `jcw_lang` before scoping. Build on `getLang/setLang` rather than a parallel path.
- When a hard predecessor is blocked, still spend one grep on the task's own Problem premise
  and put any stale-premise finding in the blocking comment (done here) so the eventual
  implementer - and the owner - can re-scope 3522/3523/3524 together.
- Related: [[jengo-cloud-workspace-pool-slot-release-and-scale-down-3673]] (same
  "brief claimed X but code already/never did X" pattern in the same repo).
