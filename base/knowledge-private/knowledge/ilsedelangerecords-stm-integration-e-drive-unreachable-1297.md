---
title: ilsedelangerecords-wordpress task 1297 — STM fresh integration + E:\ drive unreachable on this host
source: task 1297 implementation session, 2026-09-04
type: pattern
date_integrated: 2026-09-04
tags: [jengowork, ilsedelangerecords, simple-translation-manager, vault-portability, no-pr-deploy]
relevance_to_jengo: two reusable findings from implementing STM multilingual support on a fresh
  WordPress site with no PR workflow — a vault-lookup portability failure and an STM
  plugin-activation-order requirement that generalizes to any fresh STM integration.
---

# Task 1297: STM integration + E:\ drive unreachable from this orchestration host

## Finding 1: `<jengo-root>` (and any other `E:\projects\*` source repo) does not
## exist on this host — a hardcoded import will fail with no useful error until you dig

`tools/deploy.py` in ilsedelangerecords-wordpress opened with
`sys.path.insert(0, r"<jengo-root>"); from jengo_vault import get_credential`. This
worked for whichever host ran the prior deploys referenced in
[[ilsedelangerecords-no-pr-ftp-deploy-git-drift-1336]] (tasks 1335-1337), but on the host this
task 1297 session ran on, `E:\` does not exist at all (`ls E:/` → "No such file or directory"),
and no copy of `jengo_vault.py` exists anywhere on `C:\` either. Same story for
`tools/build_import.py`'s `ASTRO = Path(r"E:\projects\ilsedelange-records-astro")` and
`MIGRATION_LYRICS` — the astro/migration source repos this project imports from are simply not
reachable from this host, at all, for any purpose (re-running the importer, checking whether
German-language lyric variants exist in the raw source, anything).

**Fix applied**: `get_credential()` in `deploy.py` now tries the `<jengo-root>` import
first (so it still works unmodified on whichever host has it), and falls back to shelling out to
`<jengo-root>\jengo-system-private\tools\vault-api.py credential <project> <cred>` (parsing
the JSON out of its human-readable stdout) when that import fails. This is the SAME
"vault-api.py CLI on this host, `jengo_vault` module on others" split documented generically in
`jengo-knowledge-private/knowledge/` for other cross-host credential gaps — worth checking for
on ANY project whose deploy tooling imports `jengo_vault` directly, not just this one.

**Generalizable takeaway**: before assuming a Jengo orchestration host is interchangeable with
whichever host wrote a project's deploy tooling, check for hardcoded `E:\`, `C:\Temp\`, or other
absolute paths outside the target repo itself — they encode an assumption about a *specific*
host's mounted drives / sibling checkouts that does not hold everywhere. `ls E:/ 2>&1` is a
one-line, near-zero-cost check to run before trusting such a script will even start.

## Finding 2: STM's `StringScanner::scan_and_register()` runs at STM's OWN activation
## time — activate it AFTER switching to the target theme, not before

Simple Translation Manager (`owner/simple-translation-manager`, vendored here from
`C:\projects\simple-translation-manager`) auto-discovers `__stm()`/`_e_stm()` calls by scanning
`get_stylesheet_directory()`/`get_template_directory()` — i.e. the CURRENTLY ACTIVE theme — as
part of its own `register_activation_hook` callback (`stm_activate()` → `StringScanner::
scan_and_register()`). If STM is activated while the site's default/previous theme is still
active, it scans the WRONG theme and registers zero of the target theme's translatable strings;
re-running the scan later still works (idempotent, keyed on `string_key + context`), but there's
no reason not to get it right the first time. The fix is just activation ORDER in the deploy
shim: `activate_plugin('your-plugin/...')` (registers any `stm_default_languages` filter your own
plugin defines, via top-level `add_filter` that runs immediately at include-time) → `switch_theme
('your-theme')` → `activate_plugin('simple-translation-manager/...')` → (belt-and-braces) an
explicit extra `STM\StringScanner::scan_and_register()` call, since it's a no-op on a second run
and costs nothing. Language configuration (`stm_default_languages` filter) is genuinely
order-safe regardless of Jengo activation shim vs. normal WordPress load, because WordPress
`include_once`s every active plugin's main file before firing `plugins_loaded` for any of
them — so a plugin's own top-level `add_filter` call is always registered before STM's
`plugins_loaded`-hooked `Database::seed_default_languages()`/`stm_init()` run, on every normal
page load, not just this one-time activation request.

## Finding 3: this archive has zero German-language content — verified, not assumed

Task 1297 asked for "DE/NL-songvariant-koppeling" (linking German/Dutch language variants of
the same song as separate `idr_song` posts). The currently-imported archive (161 `idr_song`
posts, `_idr_language` meta only ever `en`/`nl`/empty) has no German content anywhere:
a full-corpus regex scan for common German function words (`und`, `nicht`, `ich`, `dich`,
`mich`, `liebe`, `herz`, `warum`, `kann`, `wenn`, ...) across all 161 posts' rendered content
found only one false-positive match (3 coincidental hits, well below any real-German-text
density). This is the same "full crawl beats spot check" technique documented in
[[ilsedelangerecords-board35-review-tasks-never-implemented-1297]]'s sibling doc — cheap (a few
seconds against 161 already-fetched posts) and strictly stronger evidence than eyeballing a
handful of song titles. Combined with Finding 1 (the astro/migration source repos aren't
reachable to check whether German content exists there but was never imported), this is a
genuine, verified data gap — not a licensing issue, not a design-decision-gate case, just
missing source access. Routed to `needs input` rather than fabricating placeholder variant
content or claiming the linking is "done" because zero pairs happen to satisfy it vacuously.

## Cross-references

- [[ilsedelangerecords-board35-review-tasks-never-implemented-1297]] — the batch-creation
  finding that first identified this task as genuinely unstarted work.
- [[ilsedelangerecords-no-pr-ftp-deploy-git-drift-1336]] — this repo's no-PR direct-to-main +
  FTP deploy convention, followed here (fast-forwarded `main` directly, no PR opened).
