---
title: Removing an integration requires grepping its shared state keys across the whole repo, not just its obvious files
source: task 869ehdrqf (a client Insights, a client-platform) — removed the Google Translate widget in favor of the existing STM WordPress translation plugin
type: pattern
date_integrated: 2026-08-12
tags: [wordpress, i18n, refactoring, localstorage, dead-code-removal, grep-discipline]
relevance_to_jengo: recurring failure mode across "rip out integration X" tasks — the removal itself is usually mechanical, the risk is always in a THIRD, unrelated file quietly reading the same global/storage key
---

# Removing an integration requires grepping its shared state keys, not just its obvious files

## Core Claims

1. When a client-side integration is removed, the files that obviously belong to it (its own widget markup, its own init script) are the easy, low-risk part of the change.
2. The real risk lives in whatever **shared browser-global state** (a `localStorage` key, a `window.*` global, a cookie name) that integration used — because an entirely unrelated component elsewhere in the codebase can be silently reading that same key for its own, unrelated purpose.
3. A file-scoped grep for the integration's own name ("google", "translate") will never surface this consumer, because the consuming file has no reason to mention the integration by name — it only references the shared key/global.
4. The only reliable way to catch this is a repo-wide grep for the **exact key/global string itself**, not the integration's name, before removing any code that writes to it.

## Key Concepts

- **Shared state key**: a `localStorage`/`sessionStorage` key, cookie name, or `window.*` global that outlives the module that first created it and can be read by any other script loaded on the same page, with zero coupling visible in either file's imports.
- **Silent breakage vs. loud breakage**: removing a widget's own DOM/script is loud if broken (visibly missing UI, console errors). Removing a shared write to a state key a third file reads is silent — that third file still runs, still returns a value (now always the fallback/default), and nothing errors. The regression only surfaces as "feature X quietly stopped working in language Y," which is much harder to attribute back to this PR.

## Architecture / Mechanism

In this task, `a client-platform`'s WordPress theme had THREE independent i18n-adjacent systems sharing one `localStorage` key, `'bi-language'`:

1. `header.php`'s own Google Translate switcher — wrote the key on every language change and on every page load (to keep Google's `googtrans` cookie in sync).
2. `main.js`'s homepage hero carousel — read the key only to decide whether to re-trigger Google's re-translation pass after swapping in fresh text nodes.
3. `tour.js` — a completely unrelated onboarding-tour walkthrough — read the SAME key to pick which language bucket of its own hand-authored `TRANSLATIONS` dictionary to show.

Grepping for `google`/`translate`/`goog-te` (the integration's own vocabulary) finds (1) and the guard clause in (2), but does **not** find (3) — `tour.js` has zero textual reference to Google Translate anywhere in the file. It was only found by a second, deliberate pass: grepping for the literal string `'bi-language'` across every `.php`/`.js`/`.ts`/`.tsx` file in the repo, independent of what the integration itself was called.

Had that second pass been skipped, removing the writes to `'bi-language'` (correct, since STM's URL-based routing makes it unnecessary going forward) would have silently broken the guided tour's language switching for every visitor — the tour would always fall back to its default language, with no error anywhere, since `getLang()` degrades gracefully on a missing/stale key rather than throwing.

## Implications for Jengo

- On any "remove integration X" task, after the obvious grep for X's own name/vocabulary, run a **second grep for every shared storage key / global the integration's own code writes to** (found by reading the integration's write sites, not by guessing) — across the *entire* repo, not just the directory the integration visually lives in.
- Treat every `localStorage.getItem(key)` / `window.someGlobal` read site found this way as a real consumer to reconcile, not dead code to ignore, even if the file has no apparent relationship to the integration being removed.
- The fix is not always "keep writing the key for the old consumer's sake" — often the cleaner fix is to point the surviving consumer at a *better*, already-existing source of truth. Here, `tour.js` was switched to read `document.documentElement.lang` (the page's own `<html lang>` attribute — already the single authoritative language source elsewhere in this exact codebase) instead of the removed `localStorage` key, which is both simpler and more correct (immediately accurate on first paint, not dependent on a JS write that used to happen asynchronously).

## Connections to Existing Knowledge

- Same root-cause family as [[generalize-hardcoded-widget-leaves-scoped-copy-behind]] (a change that's correct in the file it targets, incomplete because a sibling/duplicate wasn't found) and [[stale-comment-claiming-shared-content-locates-missing-wiring]] (grep the claimed shared mechanism's actual call sites, don't trust what a comment says is shared) — all three are instances of "the risk is in the consumer you didn't think to look for, not the producer you're editing."

## Actionable Takeaways

- For "remove/replace integration X" tasks: grep by X's vocabulary first (obvious files), then grep by X's *shared state keys* second (the files that will actually break silently).
- When a shared key's only remaining consumer would otherwise regress, check whether a better single-source-of-truth already exists elsewhere in the codebase (a DOM attribute, a value already computed server-side) before deciding the key must be preserved just to keep that consumer alive.
