---
title: Contradictory multi-agent i18n claims — verify live code and site, not either side's citations
source: task 869em6p64 (a client Insights, Category/Subcategory/Type zh/ar translation gap)
type: pattern
date_integrated: 2026-08-20
tags: [a client-insights, i18n, clickup-thread-contradiction, verification, wp-stm]
relevance_to_jengo: recurring failure mode in the a client i18n task cluster — two agents can both cite real file:line evidence and still disagree, because the codebase has multiple independently-seeded translation files covering overlapping or same-sounding key namespaces
---

# Contradictory multi-agent i18n claims — verify live code and site, not either side's citations

## Core Claims

1. On task 869em6p64, the ClickUp thread alternated between "already fixed, verified live" (citing `bi-react-i18n.php`'s `bi_react_i18n_translation_seed()`, 0 zh/ar rows found) and "still broken" (citing the same function, same 0 rows) — but a THIRD file, `bi-react-i18n-seed.php` (added later by PR #1074/#1079, same 104 `rf.category_page.*`/`rf.type.*` keys, full zh/ar coverage), was the one actually rendering. Both sides had real file:line citations; neither was lying, but one was checking a stale/superseded source.
2. The existing guidance ("trust file:line citations over a blanket 'I found nothing' dismissal") does not resolve this case — both sides had citations. The tie-breaker was independently fetching the live site (`curl` the actual `/zh/...` and `/ar/...` URLs) and grepping the rendered HTML/JSON payload for the specific strings in dispute, plus reading `functions.php` to see which files are actually `require_once`'d and in what order.
3. The task's own DoD phrase ("the shared BCC certification section — title, 6-step process, trust items") turned out to name TWO different, independently-seeded features in this codebase: the footer's condensed BCC widget (`footer.bcc.*` in `bi-chrome-i18n.php`, already fully zh/ar-translated) and the dedicated `/bcc/` page's fuller pillars/steps/trust content (`bcc.pillar.*`/`bcc.step.*`/`bcc.trust.*` in `bi-propose-bcc-collection-i18n.php`, genuinely 0% zh/ar). A UI-feature name in a task description does not map 1:1 to a single code location — it can be satisfied by one seed file and still broken in a sibling one with a similar name.
4. A useful narrowing signal: grep the actual React page component (`pages/CategoryPage.tsx`, `pages/TypePage.tsx`) for which `stm()`/`bi_stm()` KEYS it literally calls, rather than trusting a component name (`CategorySlider.tsx`, `TypeSlider.tsx`) that sounds like it belongs to that page. In this codebase, `pages/CategoryPage.tsx`/`pages/TypePage.tsx` use a private `useCardSlider` hook and never import `CategorySlider`/`TypeSlider`/`GallerySlider` at all — those components (and their nl/de-only, zh/ar-missing keys) are dead weight for THIS page, likely used elsewhere (Home), and grepping for "this component's name appears in the global i18n catalog dump embedded in the page" is a false positive — the catalog is embedded in full on every page regardless of which components actually mount.

## Key Concepts

- **Seed-file supersession**: this theme's i18n pattern is "one seed file per PR round," check-then-insert, never-overwrite. A later round frequently adds a NEW file (`bi-react-i18n-seed.php`, `bi-search-grade-i18n-seed.php`, etc.) covering keys an earlier file already registered but left untranslated for non-nl/de locales — the earlier file's `bi_react_i18n_translation_seed()` genuinely still has 0 zh/ar rows forever; that is not a bug, it is superseded by the newer file's own separate seeding function hooked at a later `init` priority.
- **Global catalog embed vs. per-page render**: `window.biI18n.strings` (or whatever populates the JSON blob dumped into every WP page) contains the FULL `react-frontend` catalog regardless of which page is loaded — an English string found inside that JSON blob is NOT proof it renders visibly on the current page. Must extract only the `rf.<page>.*` keys the ACTUAL page component calls, and ideally confirm those specific keys' rendered values, not just "the literal English word appears somewhere in the raw HTML."

## Key Relations

- Two agents citing the same function name with the same finding (0 rows) can both be factually correct about that ONE file and still reach opposite overall conclusions, if a sibling file with an overlapping key namespace was added later and neither agent checked `functions.php`'s `require_once` list to see what else loads.
- A task's plain-English feature name ("the BCC certification section") is not guaranteed to be single-sourced in code — a codebase with several rounds of i18n patches for the "same" visual concept can leave one instance fixed and a same-named sibling instance broken.

## Architecture / Mechanism

Verification sequence that resolved the contradiction (repeatable):
1. `grep -c "'zh'" <candidate-file>` on every file matching the disputed key prefix/name, not just the ONE file either side cited.
2. `grep -n "require_once.*<filename>" functions.php` to confirm which files are actually wired and in what load order (later `require_once` + higher `add_action` priority = what actually seeds last / wins on conflict, though this theme's convention is check-then-insert so order rarely matters for correctness, only for "does it run at all").
3. `curl` the actual disputed live URL(s) for BOTH locales, extract the exact key-prefixed JSON entries (`rf.category_page.*`, `bcc.pillar.*`, etc.) via a small Python script, and manually inspect the DECODED (unicode-unescaped) values — not just grep counts, since the global catalog blob makes raw grep counts misleading (a key can appear in the JSON payload without ever being rendered visibly).
4. Grep the actual React page component file for which `stm()` keys it calls, to separate "this key belongs to a component that mounts on this page" from "this key exists somewhere in the global catalog."

## Implications for Jengo

- When a ClickUp thread has TWO OR MORE rounds of contradicting "fixed" vs "still broken" claims that both cite specific files/functions, do not average or split the difference — independently re-derive ground truth via live `curl` + code grep across ALL files matching the disputed key namespace, not just the one file either side already checked.
- For a client Insights i18n tasks specifically: before concluding a `rf.*`/`bcc.*`/`footer.*` namespace is untranslated, `grep -rl` for that key PREFIX (not just the specific function name) across every `inc/*.php` in the theme — there is a real chance a later round already covers it via a differently-named seed file.
- A task's feature name is a hint, not a spec pointer — always confirm which literal `bi_stm()`/`stm()` KEY the live page actually calls for the disputed UI element before assuming the task's chosen file is the only relevant one.

## Connections to Existing Knowledge

- [[a client-i18n-followup-chain-shared-block-at-scope-boundary-869ek3x2t]] — a related but distinct failure mode (scope boundary blindness within ONE file); this doc is about ACROSS-file supersession and naming collisions.
- [[a client-i18n-key-rename-required-when-english-meaning-changes]]
- [[headless-verify-wp-stm-seed-idempotency-via-fakewpdb-stub]] — the FakeWpdb harness pattern used to write `test_869em6p64_bcc_page_i18n_harness.php`'s sibling-style verification for this task.

## Actionable Takeaways

- Before trusting either side of a contradicting i18n ClickUp thread, run: `grep -rl "'zh'\|'ar'" wordpress/theme/inc/*.php` for the disputed key prefix, and diff which files actually have the coverage vs. which one either agent cited.
- Always curl the live disputed URL(s) directly rather than trusting a prior agent's "verified live" claim — a raw grep count on the fetched HTML is not sufficient either, since the global i18n catalog JSON blob inflates false-positive matches; extract and decode only the specific key-prefixed values that map to the disputed page's actual component.

## Addendum (2026-08-21, same task, round 6+)

This doc's diagnosis was correct and already existed — yet FIVE MORE ClickUp
comment rounds on 869em6p64 happened after 2026-08-20 (this doc's
`date_integrated`) and every one of them repeated the exact single-file
mistake this doc already warns against, each re-concluding "104
rf.category_page.*/rf.type.* keys still have zero zh rows" from
`bi-react-i18n.php` alone. The knowledge existing in this repo did not stop
the loop — either it wasn't surfaced to those sessions' context at task-start,
or it was surfaced but not weighted over the session's own fresh grep. This
is a retrieval/trust problem, not a missing-knowledge problem.

What finally broke the loop this round: instead of grepping+reading (which
is exactly what produced 5 confident-but-wrong conclusions), build the ACTUAL
runtime resolution mechanically — extract the real `bi_stm()` from
`functions.php`, `eval()` both seed files' array-returning functions in real
`init` **priority order** (20 then 21) into a mock `wp_stm_translations`
table with the same never-overwrite semantics, then query it per key/lang.
This is strictly stronger than reading source: it can't be fooled by a
plausible-looking but wrong mental model of which file "wins", because it
replays the actual mechanism. Cross-checked with a real headless-browser
render (Playwright, not curl — a curl fetch only gets the pre-hydration HTML
shell + the raw JSON data payload, not what a real browser shows after
React hydrates) of `/zh/` and `/ar/` on a Category, a Subcategory-listing,
and a Type page: zero English leftovers in template chrome, confirming the
harness's conclusion. Verdict: not reproducible, task closed at `testing`
with no new PR (a redundant zh/ar seed added to `bi-react-i18n.php` would
have been inert — the never-overwrite recipe means the already-live rows
from `bi-react-i18n-seed.php` win regardless).

**Broader implication**: for ANY task with 3+ prior contradicting rounds
already in its ClickUp thread, check `jengo-knowledge-private/knowledge/`
for an existing doc on that exact task ID or key namespace BEFORE spending a
fresh investigation pass — and if one exists and the thread still shows the
same mistake happening after the doc's `date_integrated`, that is itself the
finding worth surfacing (a knowledge-routing gap), separate from whatever
the original technical diagnosis was.

## Update 2026-08-21 (round 3, PR #1165)

This exact ticket produced a THIRD failure mode, distinct from both above: the
`rf.category_page.*`/`rf.type.*` catalog this doc covers was genuinely fully
fixed and re-confirmed live yet again this round — but a completely separate
catalog for the SAME visible /bcc/ page, `rf.bcc.*` (18 keys: hero title,
section eyebrows, stat labels, closing quote — registered in the same
`bi-react-i18n.php` file as this doc's subject, but a different key prefix),
had never had fr/ar/zh added at all, and had gone unnoticed through 6 rounds
of "is this ticket done" checks because every check was scoped to either this
doc's namespace or `bcc.pillar.*/bcc.step.*/...` (PR #1161's namespace) —
never to "every rf.* key BccPage.tsx actually reads". Full writeup:
[[a client-i18n-multiple-catalogs-per-page-closed-diagnosis-not-final-869em6p64]].
Fixed by PR #1165, seed version bumped to react-frontend-v7.
